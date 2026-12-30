"""Compare TIFF and BigTIFF directory choices with PhotoCraft and libtiff."""
import json
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from check_fx import binary, oracle
from check_layer_warp import run


def pyramid(path):
    # First directory is reduced. The third becomes a child of the second.
    data = bytearray(path.read_bytes())
    order = 'little' if data[:2] == b'II' else 'big'
    slot = 8 if int.from_bytes(data[2:4],order) == 43 else 4
    header = 8 if slot == 8 else 2
    stride = 4+2*slot

    def put(v,n=slot):
        return v.to_bytes(n,order)

    def get(p,n=slot):
        return int.from_bytes(data[p:p+n],order)

    dirs = []
    pos = get(slot)
    while pos:
        count = get(pos,header)
        start = pos+header
        end = start+stride*count
        dirs.append({get(p,2):data[p:p+stride] for p in range(start,end,stride)})
        pos = get(end)
    assert len(dirs) == 4

    def append(i,link,child=None):
        fields = dirs[i]
        if child is not None:
            fields[330] = put(330,2)+put(18 if slot==8 else 13,2)+put(1)+put(child)
        if i == 0:
            fields[254] = put(254,2)+put(4,2)+put(1)+put(1,4)+bytes(slot-4)
        data.extend(bytes(-len(data)%slot))
        offset = len(data)
        data.extend(put(len(fields),header))
        data.extend(b''.join(fields[k] for k in sorted(fields)))
        data.extend(put(link))
        return offset

    child = append(2,0)
    last = append(3,0)
    main = append(1,last,child)
    data[slot:slot*2] = put(append(0,main))
    path.write_bytes(data)


def fixture(folder):
    inputs = []
    sources = []
    for i,size in enumerate([(19,17),(111,75),(33,31),(127,33)]):
        im = Image.frombytes('RGBA',size,random.Random(i+42).randbytes(size[0]*size[1]*4))
        im.save(folder/f'{i}.png')
        sources.append(f'{i}.tif')
        im.save(folder/sources[-1])
    for fmt in ('classic','big'):
        for endian in ('B','L'):
            for layout,flags in [('strip','-s -r 20 -c packbits'),('tile','-t -w 32 -l 32 -c zip:2'),
                                 ('plane','-t -w 48 -l 32 -p separate -c lzw:2'),
                                 ('zplane','-t -w 48 -l 32 -p separate -c zip:2')]:
                base = f'{fmt}-{endian}-{layout}'
                name = base+'.tif'
                subprocess.run(['tiffcp',*(['-8'] if fmt=='big' else []),'-'+endian,
                                *flags.split(),*sources,name],cwd=folder,check=True)
                inputs.append(name)
                other = base+'-sub.tif'
                (folder/other).write_bytes((folder/name).read_bytes())
                pyramid(folder/other)
                inputs.append(other)
    (folder/'inputs.txt').write_text('\n'.join(inputs))


def reject(folder,commands,error):
    (folder/'bad.json').write_text(json.dumps(dict(commands=commands)))
    result = subprocess.run([binary,'--script','bad.json'],cwd=folder,capture_output=True)
    assert result.returncode==1 and error in result.stdout+result.stderr, result


def compare(folder):
    names = (folder/'inputs.txt').read_text().splitlines()
    differences = []
    for name in names:
        default = int((folder/(name+'.default')).read_text())
        assert default == int('-sub.' in name)
        for i in range(5):
            src = Image.open(folder/f'{default if i==4 else i}.png').convert('RGBa')
            step = dict(op='open',path=name)
            if i != 4:
                step['tiff_page'] = i
            out = f'{name}.{i}.png'
            run(folder,[dict(step,op='load'),dict(op='save',path='preview.png'),
                        step,dict(op='save',path=out)])
            preview = Image.open(folder/'preview.png').convert('RGBa')
            assert preview.crop((0,0,*src.size)).tobytes() == src.tobytes(),(name,i,'load')
            image = Image.open(folder/out).convert('RGBa')
            assert image.size == src.size and image.tobytes() == src.tobytes(),(name,i,'libtiff')
            reference = (folder/f'{name}.{i}.rgba').read_bytes()
            if image.tobytes() != reference:
                # Pinned PhotoCraft loses blue on this single-tile LZW page.
                # Keep libtiff's pixels and report the divergence, never count it as parity.
                assert '-plane' in name and i == 2,(name,i,'PhotoCraft')
                missing_blue = bytearray(image.tobytes())
                missing_blue[2::4] = bytes(src.width*src.height)
                assert reference == missing_blue, (name,i,'unexpected channel difference')
                # Pillow does not recognize big-endian BigTIFF. Verify the same
                # four compressed tile streams in a classic TIFF with libtiff.
                control = folder/'classic-L-plane.tif'
                with Image.open(control) as lib:
                    lib.seek(i)
                    buf = control.read_bytes()
                    data = (folder/name).read_bytes()
                    for pos,n in zip(lib.tag_v2[324],lib.tag_v2[325],strict=True):
                        assert buf[pos:pos+n] in data
                    assert lib.convert('RGBa').tobytes() == image.tobytes()
                differences.append(name)
    name = 'big-B-tile-sub.tif'
    data = (folder/name).read_bytes()
    for page in [-1,4]:
        reject(folder,[dict(op='open',path=name,tiff_page=page)],b'page out of range')
    reject(folder,[dict(op='open',path=name,tiff_page=1),dict(op='save',path=name)],b'choose a new file')
    reject(folder,[dict(op='open',path=name,tiff_page=1),dict(op='save',path='./'+name)],b'choose a new file')
    assert (folder/name).read_bytes()==data
    first = int.from_bytes(data[8:16],'big')
    end = first+8+20*int.from_bytes(data[first:first+8],'big')
    for pos,value in [(4,b'xx'),(6,b'xx'),(8,b'X'*8),(first,b'X'*8),(end,data[8:16])]:
        bad = bytearray(data)
        bad[pos:pos+len(value)] = value
        (folder/'broken.tif').write_bytes(bad)
        reject(folder,[dict(op='open',path='broken.tif')],b'unsupported TIFF')
    print(f'{len(names)*5} TIFF page imports matched source on open and load, {len(names)*5-len(differences)} matched PhotoCraft; '
          f'{len(differences)} missing-blue reference differences; nine refusals checked')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_pages','engine-core')
        compare(folder)
