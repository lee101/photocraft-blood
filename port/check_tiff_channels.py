"""Exchange RGB8 TIFF extra planes and Photoshop metadata with pinned PhotoCraft."""
import json
import struct
import tempfile
import zlib
from pathlib import Path

from PIL import Image
from psd_tools import PSDImage
from check_channels import same
from check_fx import oracle
from check_layer_warp import run


def cases():
    select = dict(op='select.rect',x=17,y=12,width=141,height=137,ellipse=True,antiAlias=True)
    alpha = dict(op='channel.new',name='Matte ü',fill='selection',indicates='masked',color='#2c66bc',opacity=31)
    spot = dict(op='channel.newSpot',name='海',fromSelection=True,color='#bc3f2e',solidity=65)
    quick = dict(op='select.editInQuickMaskMode')
    opts = dict(op='channel.options',channel='quickMask',indicates='selected',opacity=60,color='#ff2288')
    for steps in ([alpha],[spot],[quick],[alpha,spot],[spot,alpha,quick,opts],
                  [alpha,dict(alpha,name='Other',indicates='selected',fill='white'),spot],
                  [dict(alpha,name=f'Mask {k}',fill='white' if k%2 else 'selection') for k in range(16)]):
        for transparency in (True,False):
            for zip_preview in (False,True):
                yield [select,*steps],transparency,zip_preview


def fixture(folder,reuse=False):
    if not reuse:
        im = Image.new('RGBA',(256,256))
        im.paste((25,75,139,160),(30,20,166,212))
        im.save(folder/'ink.png')
        run(folder,[dict(op='add_layer',name='Ink'),dict(op='load',path='ink.png'),
                    dict(op='save',path='src.psd')])
    jobs = []
    for i,(steps,alpha,compressed) in enumerate(cases()):
        jobs.append((steps,alpha))
        run(folder,[dict(op='open',path='src.psd'),*steps,
                    dict(op='save',path=f'{i}.blood.tif',tiff_layers=True,tiff_zip=compressed,tiff_transparency=alpha),
                    dict(op='save',path=f'{i}.copy.tif',tiff_layers=False,tiff_zip=compressed,tiff_transparency=alpha)])
    (folder/'cases.json').write_text(json.dumps(jobs))


def check_planes(path,listing,raw,alpha):
    data = path.read_bytes()
    assert data[:4] == b'MM\0*'
    pos, = struct.unpack_from('>I',data,4)
    count, = struct.unpack_from('>H',data,pos)
    tags = {}
    for i in range(count):
        start = pos+2+12*i
        tag,kind,n,off = struct.unpack_from('>HHII',data,start)
        if kind not in (3,4):
            continue
        size = 2 if kind==3 else 4
        tags[tag] = struct.unpack_from('>'+('H' if size==2 else 'I')*n,data,start+8 if n*size<=4 else off)
    samples, = tags[277]
    n = samples-3-int(alpha)
    assert tags[338] == (2,)*int(alpha)+(0,)*n and len(raw)==n*65536
    pixels = bytearray()
    for offset,size in zip(tags[273],tags[279],strict=True):
        strip = data[offset:offset+size]
        pixels.extend(zlib.decompress(strip) if tags[259]==(8,) else strip)
    assert len(pixels)==65536*samples
    for k in range(n):
        plane = pixels[3+int(alpha)+k::samples]
        if k < len(listing['alpha']) and listing['alpha'][k]['spot']:
            plane = bytes(255-x for x in plane)
        assert plane==raw[k*65536:(k+1)*65536],(path,k)


def compare(folder):
    for i,(_,alpha,_) in enumerate(cases()):
        raw = (folder/f'{i}.raw').read_bytes()
        for key in ('blood','copy','ref','flat'):
            name = f'{i}.{key}.tif'
            reply = json.loads((folder/f'{i}.{key}.reply').read_text())
            listing, = run(folder,[dict(op='open',path=name),dict(op='channel.list'),
                                   dict(op='save',path='back.tif',tiff_layers=True,tiff_transparency=alpha),
                                   dict(op='save',path='layers.psd')])
            assert same(reply,listing),(i,key,reply,listing)
            assert len(PSDImage.open(folder/'layers.psd')) == (1 if key in ('flat','copy') else 2),(i,key)
            check_planes(folder/'back.tif',listing,raw,alpha)
    print(f'{i+1} TIFF channel workflows, four imports each, exact channel samples')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_channels','engine-paint')
        compare(folder)
