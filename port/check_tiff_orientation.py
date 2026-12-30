"""Per-IFD orientation of flat TIFFs, stored coordinates of Adobe layers."""
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from check_fx import oracle
from check_layer_warp import run
from check_split import samples
from check_tiff_gray import packed


def pages(src,output):
    # Eight IFDs share one set of strips/tiles; alternate SHORT and LONG.
    data = bytearray(src.read_bytes())
    order = 'little' if data[:2] == b'II' else 'big'
    slot = 8 if int.from_bytes(data[2:4],order)==43 else 4
    header = 8 if slot==8 else 2
    stride = 4+2*slot

    def get(p,n=slot):
        return int.from_bytes(data[p:p+n],order)

    def put(v,n=slot):
        return v.to_bytes(n,order)

    pos = get(slot)
    start = pos+header
    fields = {get(p,2):data[p:p+stride] for p in range(start,start+get(pos,header)*stride,stride)}
    link = 0
    for turn in range(8,0,-1):
        size = 4 if turn in (2,5,7) else 2
        fields[274] = put(274,2)+put(4 if size==4 else 3,2)+put(1)+put(turn,size)+bytes(slot-size)
        data.extend(bytes(-len(data)%slot))
        pos = len(data)
        data.extend(put(len(fields),header))
        data.extend(b''.join(fields[k] for k in sorted(fields)))
        data.extend(put(link))
        link = pos
    data[slot:slot*2] = put(link)
    output.write_bytes(data)


def fixture(folder):
    names = []
    w,h = 77,49

    def add(name):
        names.append(name+'.tif')
        pages(folder/'encoded.tif',folder/names[-1])

    for i,mode in enumerate(['RGB','RGBA','L','LA','CMYK','LAB']):
        im = Image.frombytes(mode,(w,h),random.Random(931+i).randbytes(w*h*len(mode)))
        im.save(folder/'base.tif')
        if mode=='RGBA':
            im.save(folder/'source.png')
        for planar in (False,True):
            args = ['-8','-B','-t','-w','32','-l','16','-p','separate'] if planar else ['-L','-s','-r','7']
            subprocess.run(['tiffcp',*args,'-c','zip:2','base.tif','encoded.tif'],cwd=folder,check=True)
            add(mode+str(int(planar)))
    for depth in (1,2,4):
        packed(folder,depth,depth,True)
        (folder/f'{depth}.src.tif').replace(folder/'encoded.tif')
        add('bits'+str(depth))
    Image.new('RGBA',(w,h),(0,136,187,120)).save(folder/'top.png')
    for layers in (False,True):
        steps = [dict(op='open',path='source.png')]
        if layers:
            steps += [dict(op='add_layer',name='Top'),dict(op='load',path='top.png')]
        run(folder,[*steps,dict(op='select.rect',x=11,y=9,width=28,height=21),
                    dict(op='channel.new',name='Matte',fill='selection'),
                    dict(op='channel.newSpot',name='Ink',color='#ff0088',solidity=.7),
                    dict(op='save',path='encoded.tif',tiff_bigtiff=layers,tiff_layers=layers,
                         tiff_compression='lzw')])
        add('layered' if layers else 'channels')
    (folder/'inputs.txt').write_text('\n'.join(names)+'\n')


def upright(im,i):
    t = Image.Transpose
    ops = [None,t.FLIP_LEFT_RIGHT,t.ROTATE_180,t.FLIP_TOP_BOTTOM,t.TRANSPOSE,t.ROTATE_270,t.TRANSVERSE,t.ROTATE_90]
    return im.transpose(ops[i]) if i else im


def compare(folder):
    names = (folder/'inputs.txt').read_text().splitlines()
    count = 0
    for name in names:
        for i in range(8):
            stem = f'{name}.{i}'
            load = dict(op='load',path=name,tiff_page=i)
            steps = [load,dict(op='save',path='preview.png'),dict(load,op='open'),
                     dict(op='save',path='live.png')]
            if not name.startswith('bits'):
                steps.append(dict(op='save',path='native.psd'))
            steps.extend([dict(op='save',path='saved.tif',tiff_layers=name=='layered.tif'),
                          dict(op='open',path='saved.tif'),dict(op='save',path='again.png')])
            run(folder,steps)
            actual = Image.open(folder/'live.png').convert('RGBa')
            loaded = Image.open(folder/'preview.png').convert('RGBa')
            if not i:
                base = actual.copy()
                flat = loaded.crop((0,0,*base.size))
            expected = upright(base,0 if name=='layered.tif' else i)
            preview = upright(flat,i)
            assert actual.size == expected.size and actual.tobytes()==expected.tobytes(),(stem,'open')
            assert loaded.crop((0,0,*preview.size)).tobytes()==preview.tobytes(),(stem,'load')
            again = Image.open(folder/'again.png').convert('RGBa')
            assert again.size==actual.size and again.tobytes()==actual.tobytes(),(stem,'save')
            ref = Image.frombytes('RGBA',actual.size,(folder/f'{stem}.rgba').read_bytes()).convert('RGBa')
            assert actual.tobytes()==ref.tobytes(),(stem,'PhotoCraft')
            if not name.startswith('bits'):
                a,b = samples(folder/'native.psd'),samples(folder/f'{stem}.ref.psd')
                assert a[:4]==b[:4],(stem,a[:4],b[:4])
                if name in ('channels.tif','layered.tif'):
                    assert a[4][-2:] == b[4][-2:],(stem,'saved channels')
                if name.startswith(('CMYK','LAB')):
                    assert a[4]==b[4],(stem,'native')
            count += 1
    print(f'{count} TIFF orientation workflows; exact reference previews, Open, Load and save/reopen')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_orientation','engine-paint')
        compare(folder)
