"""Compare RGB8 Reduce Noise, JPEG boundaries, PSD and layered TIFF to PhotoCraft."""
from pathlib import Path
import tempfile
from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_oil import CROSS, prepare as cross

OP = 'filter.noise.reduceNoise'
BLOCK = (531,281)


def jobs():
    settings = [dict(op=OP),dict(op=OP,strength=0,reduceColorNoise=0,sharpenDetails=0),
                dict(op=OP,strength=10,preserveDetails=0,reduceColorNoise=0,sharpenDetails=0),
                dict(op=OP,strength=0,reduceColorNoise=100,sharpenDetails=0),
                dict(op=OP,strength=0,reduceColorNoise=0,sharpenDetails=100),
                dict(op=OP,strength=0,reduceColorNoise=0,sharpenDetails=0,removeJpegArtifact=True),
                dict(op=OP,strength=10,preserveDetails=100,reduceColorNoise=100,sharpenDetails=100,
                     removeJpegArtifact=True),
                dict(op=OP,strength=3.75,preserveDetails=64.5,reduceColorNoise=68.75,sharpenDetails=47.5),
                dict(op=OP,strength=.1,reduceColorNoise=1,sharpenDetails=1,removeJpegArtifact=True),
                dict(op=OP,strength=9.95,preserveDetails=23.25,reduceColorNoise=33,removeJpegArtifact=True)]
    settings += [dict(op=OP,strength=-1,preserveDetails=110),dict(op=OP,strength=13,reduceColorNoise=-1)]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(9,7),(63,47)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for step in (settings[0],settings[5],settings[6],settings[7],settings[9]):
        yield 'pixels',[dict(op='select.rect',x=11,y=5,width=42,height=31,feather=3),step]
        yield 'cross',[step]
        yield 'block',[step]
        yield 'block',[dict(op='select_rect',x0=13,y0=17,x1=519,y1=280),step]
        yield 'inset',[dict(op='filter.blur.boxBlur',radius=3),step]
    for replace in (False,True):
        for first,patch in [(settings[1],dict(sharpenDetails=80)),(settings[3],dict(strength=5)),
                            (settings[6],dict(removeJpegArtifact=False)),(settings[7],dict(reduceColorNoise=75))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        yield src,[settings[0],settings[9]]
        yield src,[dict(op='filter.stylize.solarize'),settings[6]]


def prepare(folder):
    cross(folder)
    image = Image.new('RGBA',BLOCK)
    for y in range(BLOCK[1]):
        for x in range(BLOCK[0]):
            v = 40 + 12*((x//8)%4) + 8*((y//8)%5) + (76 if x > 252 else 0)
            image.putpixel((x,y),(v,v+(x%3),v+y%7,128 if y%7 else 255))
    image.save(folder/'block.png')
    detail.run(folder,[dict(op='open',path='block.png'),dict(op='save',path='block.psd')],size=BLOCK)


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=OP,**{k:v}) for k,v in [('preserveDetails',-1),('reduceColorNoise',101),
               ('sharpenDetails',-1),('sharpenDetails',101)]]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),
                   'cross':(CROSS,'cross.png'),'block':(BLOCK,'block.png')},raster=('pixels','cross','block'),
                   retained=lambda steps: True)
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','cross','block'):
            assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
