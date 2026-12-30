"""Exchange RGB8 TIFF image pyramids and BigTIFF files with pinned PhotoCraft."""
import itertools
import json
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from check_layer_warp import run
from check_fx import binary, oracle


SIZES = [(64,64), (65,1), (259,143), (501,287)]


def fixture(folder,reuse=False):
    jobs = []
    for k,(w,h) in enumerate(SIZES):
        src = f'source{k}.psd'
        if not reuse:
            im = Image.frombytes('RGBA',(w,h),random.Random(521+k).randbytes(w*h*4))
            im.paste((0,0,0,0),(0,0,w//3,h//3))
            im.save(folder/'ink.png')
            steps = [dict(op='open',path='ink.png'),dict(op='add_layer',name='Top')]
            if k == 3:
                steps.append(dict(op='select.rect',x=12,y=17,width=340,height=211,ellipse=True))
                steps.extend(dict(op='channel.new',name=f'Matte {j}',fill='selection') for j in range(4))
                steps.append(dict(op='channel.newSpot',name='Sea',fromSelection=True,color='#bc3f2e',solidity=65))
            run(folder,[*steps,dict(op='save',path=src)])
        flags = (False,True)
        for big,layers,alpha,codec in itertools.product(flags,flags,flags,['none','zip','lzw','packbits']):
            pyramid = k != 2 or layers or alpha
            name = f'{len(jobs)}.blood.tif'
            run(folder,[dict(op='open',path=src),dict(op='save',path=name,tiff_bigtiff=big,
                        tiff_pyramid=pyramid,tiff_layers=layers,tiff_transparency=alpha,tiff_compression=codec)])
            jobs.append([src,big,pyramid,layers,alpha,codec])
    (folder/'cases.json').write_text(json.dumps(jobs))


def compare(folder):
    jobs = json.loads((folder/'cases.json').read_text())
    total = 0
    for i,(src,big,pyramid,layers,alpha,codec) in enumerate(jobs):
        w,h = SIZES[int(src[6])]
        if big and layers and alpha and pyramid:
            subprocess.run([binary,'convert',src,'cli.tif','--bigtiff','--tiff-pyramid',
                            '--tiff-layers','--tiff-compression',codec],cwd=folder,check=True)
            assert (folder/'cli.tif').read_bytes()==(folder/f'{i}.blood.tif').read_bytes()
        Image.new('RGBA',(w,h)).save(folder/'blank.png')
        j = 0
        while True:
            expected = (folder/f'{i}.{j}.raw').read_bytes()
            # Pillow's header reader needs little-endian BigTIFF. Check the
            # actual exported file directly, without libtiff normalization.
            if big and src != 'source3.psd':
                with Image.open(folder/f'{i}.blood.tif') as image:
                    image.seek(j)
                    assert image.size == (w,h) and image.tobytes() == expected,(i,j)
            if big and layers and alpha and pyramid and j:
                subprocess.run([binary,'convert','cli.tif','cli.png','--tiff-page',str(j)],
                               cwd=folder,check=True)
                with Image.open(folder/'cli.png') as image:
                    assert image.convert('RGBA').tobytes()==expected
            for key in ('ref','blood'):
                path = f'{i}.{key}.tif'
                if j == 0:
                    steps = [dict(op='open',path='blank.png'),dict(op='load',path=path)]
                else:
                    steps = [dict(op='open',path=path,tiff_page=j)]
                run(folder,[*steps,dict(op='save',path='back.png')])
                with Image.open(folder/'back.png') as image:
                    assert image.size == (w,h),(i,j,key,image.size)
                    assert image.convert('RGBA' if alpha else 'RGB').tobytes()==expected,(i,j,key)
            total += 1
            if not pyramid or max(w,h)<=64:
                break
            j += 1
            w,h = (w+1)//2,(h+1)//2
    print(f'{len(jobs)} TIFF pyramid workflows, {total} exact previews from each writer')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_pyramid','engine-core')
        compare(folder)
