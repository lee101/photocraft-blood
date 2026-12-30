"""Transparent Lab8: native pixels, PSD composite, flat TIFF, paper and pyramids."""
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
from check_split import samples


def fixture(folder,reuse=False):
    jobs = []
    w,h = 97,69
    pixels = bytearray(random.Random(159).randbytes(w*h*4))
    pixels[:16] = bytes.fromhex('00000000 1289fe00 80ff0001 78bbccff')
    (folder/'input.bin').write_bytes(pixels)
    codecs = ['none','packbits','lzw','zip']
    for photo,tiled,planar,big in itertools.product((8,9),(False,True),(False,True),(False,True)):
        name = f'{len(jobs)}.src.tif'
        if not reuse:
            data = bytearray(pixels)
            if photo == 8:
                for k in range(0,len(data),4):
                    data[k+1] ^= 128
                    data[k+2] ^= 128
            Image.frombytes('RGBA',(w,h),bytes(data)).save(folder/'base.tif')
            args = ['-t','-w','32','-l','16'] if tiled else ['-s','-r','9']
            if big:
                args.append('-8')
            compression = ('none','packbits','zip:2','lzw:2')[len(jobs)//2%4]
            subprocess.run(['tiffcp',*args,'-B' if photo==8 else '-L','-c',compression,
                            '-p','separate' if planar else 'contig','base.tif',name],
                           cwd=folder,check=True)
            subprocess.run(['tiffset','-s','262',str(photo),name],cwd=folder,check=True)
        for alpha in (True,False):
            jobs.append([name,[],big,alpha])
    select = dict(op='select.rect',x=9,y=8,width=47,height=37)
    brush = dict(op='paint.stroke',points=[[11,13],[69,57]],size=21,seed=7,color='#4288c4',
                 opacity=.73,hardness=.67)
    fill = dict(op='edit.fill',color='#1144bb',opacity=53)
    for steps in ([brush],[dict(brush,erase=True)],[brush,dict(brush,erase=True)],
                  [select,dict(brush,target=dict(color=1))],[select,fill],
                  [select,dict(fill,target=dict(color=2))],[select,dict(fill,opacity=100)],
                  [select,dict(fill,mode='multiply')],[select,dict(fill,mode='screen')],
                  [select,dict(op='channel.new',name='Matte',fill='selection')],
                  [select,dict(op='channel.newSpot',name='Coat',color='#210499',solidity=.7)]):
        for alpha in (True,False):
            jobs.append(['30.src.tif',steps,len(jobs)%2==0,alpha])
    (folder/'jobs.json').write_text(json.dumps(jobs))
    for i,(src,steps,big,alpha) in enumerate(jobs):
        run(folder,[dict(op='open',path=src),*steps,dict(op='save',path=f'{i}.blood.psd'),
                    dict(op='save',path=f'{i}.blood.tif',tiff_bigtiff=big,tiff_pyramid=True,
                         tiff_transparency=alpha,tiff_compression=codecs[i%4])])


def native(path):
    doc = PSDImage.open(path)
    assert doc.color_mode == 9 and len(doc) == 1,path
    layer = doc[0]
    assert layer.bbox == (0,0,*doc.size),path
    planes = {int(c.id): d.get_data(*doc.size,8)
              for c,d in zip(layer._record.channel_info,layer._channels,strict=True)}
    return b''.join(planes[k] for k in (0,1,2)) + planes.get(-1,bytes([255])*(doc.width*doc.height))


def planar(raw,alpha):
    step = 4 if alpha else 3
    data = b''.join(raw[k::step] for k in range(step))
    return data if alpha else data+bytes([255])*(len(raw)//3)


def compare(folder):
    jobs = json.loads((folder/'jobs.json').read_text())
    for i,(src,steps,big,alpha) in enumerate(jobs):
        expected = native(folder/f'{i}.ref.psd')
        if not steps:
            assert expected == planar((folder/'input.bin').read_bytes(),True),i
        assert native(folder/f'{i}.blood.psd') == expected,i
        assert samples(folder/f'{i}.blood.psd') == samples(folder/f'{i}.ref.psd'),(i,'merged PSD')
        assert native(folder/f'{i}.psd.back.psd') == expected,i
        run(folder,[dict(op='open',path=f'{i}.ref.psd'),dict(op='save',path='back.psd')])
        assert native(folder/'back.psd') == expected,i
        assert samples(folder/'back.psd') == samples(folder/f'{i}.ref.psd'),(i,'PSD reopen')
        for j in range(2):
            raw = (folder/f'{i}.ref.{j}.raw').read_bytes()
            assert raw == (folder/f'{i}.blood.{j}.raw').read_bytes(),(i,j)
            if not j:
                assert native(folder/f'{i}.tif.back.psd') == planar(raw,alpha),i
            for tag in ('blood','ref'):
                run(folder,[dict(op='open',path=f'{i}.{tag}.tif',tiff_page=j),
                            dict(op='save',path='reply.psd')])
                assert native(folder/'reply.psd') == planar(raw,alpha),(i,j,tag)
    print(f'{len(jobs)} transparent Lab workflows, {2*len(jobs)} exact IFDs, '
          f'{2*len(jobs)} exact merged PSDs and {7*len(jobs)} native reopens')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_laba','engine-paint')
        compare(folder)
