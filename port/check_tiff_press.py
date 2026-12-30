"""Compare native CMYK plates in TIFF, its embedded layer data and the PSD exchange."""
import itertools
import json
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from psd_tools import PSDImage
from check_fx import oracle
from check_layer_warp import run
from check_press_layers import W, H, psd
from check_press_mask import layers


def fixture(folder, reuse=False):
    if not reuse:
        raw = random.Random(621).randbytes(4*W*H)
        Image.frombytes('CMYK',(W,H),raw).save(folder/'base.tif')
    jobs = []
    for planar,tile,big,codec in itertools.product((False,True),(False,True),(False,True),
                                                   ('none','packbits','zip','lzw')):
        i = len(jobs)
        name = f'{i}.src.tif'
        if not reuse:
            args = ['-t','-w','32','-l','16'] if tile else ['-s','-r','7']
            if big:
                args.append('-8')
            compression = codec+':2' if codec in ('zip','lzw') else codec
            subprocess.run(['tiffcp',*args,'-B' if i%2 else '-L','-c',compression,
                            '-p','separate' if planar else 'contig','base.tif',name],
                           cwd=folder,check=True)
        jobs.append([name,[],i%2==1,big,True])
    for bottom in (False,True):
        name = f'stack{int(bottom)}.psd'
        (folder/name).write_bytes(psd([(b'norm',255,bottom,True),(b'mul ',157,True,True)]))
        select = dict(op='select.rect',x=9,y=8,width=44,height=32)
        brush = dict(op='paint.stroke',points=[[20,12],[35,41]],size=11,seed=7,color='#4288c4')
        for steps in ([],[brush],[select,dict(op='edit.fill',color='#0675cc',opacity=47)],
                      [select,dict(op='layer.layerMask.revealSelection')],
                      [select,dict(op='channel.new',name='Matte',fill='selection')],
                      [select,dict(op='channel.newSpot',color='#210499',name='Coat',solidity=.7)]):
            for layered,alpha in itertools.product((True,False),repeat=2):
                if not layered and steps and 'channel.' in steps[-1]['op']:
                    continue
                jobs.append([name,steps,layered,len(jobs)%3==0,alpha])
    (folder/'press.json').write_text(json.dumps(jobs))
    for i,(name,steps,layered,big,alpha) in enumerate(jobs):
        run(folder,[dict(op='open',path=name),*steps,dict(op='save',path=f'{i}.blood.psd'),
                    dict(op='save',path=f'{i}.blood.tif',tiff_layers=layered,tiff_bigtiff=big,
                         tiff_transparency=alpha,tiff_pyramid=True,
                         tiff_compression=['none','zip','lzw','packbits'][i%4])])


def reduced(path, raw):
    doc = PSDImage.open(path)
    assert doc.color_mode == 4 and doc.size == ((W+1)//2,(H+1)//2) and len(doc) == 1
    layer = doc[0]
    planes = {int(c.id): d.get_data(doc.width,doc.height,8)
              for c,d in zip(layer._record.channel_info,layer._channels,strict=True)}
    step = len(planes)
    assert step in (4,5) and len(raw) == doc.width*doc.height*step
    inverse = bytes(range(255,-1,-1))
    for k in range(4):
        assert planes[k].translate(inverse) == raw[k::step], (path,k)
    if step == 5:
        assert planes[-1] == raw[4::step], path


def compare(folder):
    jobs = json.loads((folder/'press.json').read_text())
    retained = 0
    for i,(name,steps,layered,big,alpha) in enumerate(jobs):
        for suffix in ('raw','half'):
            a = (folder/f'{i}.ref.{suffix}').read_bytes()
            b = (folder/f'{i}.blood.{suffix}').read_bytes()
            assert a == b,(i,suffix,len(a),len(b),max(abs(x-y) for x,y in zip(a,b)))
        if i < 32:
            assert (folder/f'{i}.ref.raw').read_bytes() == Image.open(folder/'base.tif').tobytes()
            if big:
                with Image.open(folder/f'{i}.blood.tif') as image:
                    assert image.mode == 'CMYK' and image.n_frames == 2
                    for page,suffix in enumerate(('raw','half')):
                        image.seek(page)
                        assert image.tobytes() == (folder/f'{i}.ref.{suffix}').read_bytes()
        for tag in ('blood','ref'):
            src = f'{i}.{tag}.tif'
            run(folder,[dict(op='open',path=src),dict(op='save',path='reply.psd'),
                        dict(op='open',path=src,tiff_page=1),dict(op='save',path='level.psd')])
            reduced(folder/'level.psd',(folder/f'{i}.ref.half').read_bytes())
            expected = layers(folder/f'{i}.ref.psd' if layered else folder/f'{i}.ref.back.psd')
            assert layers(folder/'reply.psd') == expected,(i,tag,'Blood reopen')
            assert layers(folder/f'{i}.{tag}.back.psd') == expected,(i,tag,'PhotoCraft reopen')
            retained += int(layered)*2
    print(f'{len(jobs)} CMYK TIFF workflows, {2*len(jobs)} exact IFD comparisons, '
          f'{2*len(jobs)} reduced imports, '
          f'{retained} layered and {4*len(jobs)-retained} flat reopens')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_press','engine-paint')
        compare(folder)
