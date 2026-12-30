"""Compare native 8-bit CIELab and ICCLab TIFF samples, including out-of-gamut values."""
import itertools
import json
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from psd_tools import PSDImage
from check_fx import oracle
from check_lab import native
from check_layer_warp import run


def fixture(folder,reuse=False):
    jobs = []
    codecs = ['none','packbits','lzw','zip']
    if not reuse:
        samples = random.Random(1003).randbytes(97*69*3)
        (folder/'input.bin').write_bytes(samples)
        for photo in (8,9):
            data = bytearray(samples)
            if photo == 8:
                for i in range(len(data)):
                    if i%3:
                        data[i] ^= 128
            Image.frombytes('RGB',(97,69),bytes(data)).save(folder/f'base{photo}.tif')
    flags = (False,True)
    for photo,tile,planar,big,codec in itertools.product((8,9),flags,flags,flags,codecs):
        i = len(jobs)
        name = f'{i}.src.tif'
        if not reuse:
            args = ['-t','-w','32','-l','32'] if tile else ['-s','-r','11']
            if big:
                args.append('-8')
            compression = codec+':2' if codec in ('zip','lzw') else codec
            subprocess.run(['tiffcp',*args,'-B' if i%2 else '-L','-c',compression,
                            '-p','separate' if planar else 'contig',f'base{photo}.tif',name],
                           cwd=folder,check=True)
            subprocess.run(['tiffset','-s','262',str(photo),name],cwd=folder,check=True)
        jobs.append([name,[],big])
    select = dict(op='select.rect',x=9,y=8,width=47,height=37)
    brush = dict(op='paint.stroke',points=[[11,13],[69,57]],size=21,seed=7,color='#4288c4')
    for name in ('0.src.tif','63.src.tif'):
        for steps in ([brush],[select,dict(brush,target=dict(color=1))],
                      [select,dict(op='edit.fill',color='#1144bb',opacity=53)],
                      [select,dict(op='channel.new',name='Matte',fill='selection')],
                      [select,dict(op='channel.newSpot',name='Coat',color='#210499',solidity=.7)]):
            jobs.append([name,steps,len(jobs)%2==0])
    (folder/'lab.json').write_text(json.dumps(jobs))
    for i,(src,steps,big) in enumerate(jobs):
        run(folder,[dict(op='open',path=src),*steps,dict(op='save',path=f'{i}.blood.psd'),
                    dict(op='save',path=f'{i}.blood.tif',tiff_bigtiff=big,tiff_pyramid=True,
                         tiff_compression=codecs[i%4])])


def check(path,raw,channel=None):
    doc = PSDImage.open(path)
    assert doc.color_mode == 9 and len(raw) == doc.width*doc.height*3,path
    planes = native(path)
    assert all(planes[k] == raw[k::3] for k in range(3)),path
    assert doc.channels == (4 if channel else 3),path
    if channel:
        assert list(doc.image_resources.get_data(1045)) == [channel+'\0'],path
        mask = doc._record.image_data.get_data(doc._record.header)[3]
        expected = bytes(255 if 9 <= x < 56 and 8 <= y < 45 else 0
                         for y in range(69) for x in range(97))
        if channel == 'Coat':
            expected = bytes(255-v for v in expected)
        assert mask == expected,path


def compare(folder):
    jobs = json.loads((folder/'lab.json').read_text())
    for i,(src,steps,big) in enumerate(jobs):
        for j in range(2):
            channel = steps[-1].get('name') if steps and not j else None
            raw = (folder/f'{i}.ref.{j}.raw').read_bytes()
            assert raw == (folder/f'{i}.blood.{j}.raw').read_bytes(),(i,j)
            if not j:
                if not steps:
                    assert raw == (folder/'input.bin').read_bytes(),i
                check(folder/f'{i}.blood.psd',raw,channel)
            for tag in ('blood','ref'):
                if not j:
                    check(folder/f'{i}.{tag}.back.psd',raw,channel)
                run(folder,[dict(op='open',path=f'{i}.{tag}.tif',tiff_page=j),
                            dict(op='save',path='reply.psd')])
                check(folder/'reply.psd',raw,channel)
    print(f'{len(jobs)} Lab TIFF workflows, {2*len(jobs)} exact IFD comparisons, '
          f'{4*len(jobs)} OpenShop and {2*len(jobs)} PhotoCraft reopens')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_lab','engine-paint')
        compare(folder)
