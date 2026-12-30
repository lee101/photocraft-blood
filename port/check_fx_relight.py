"""RGB8 relight, including the streaming threshold and retained Smart Filters."""
from pathlib import Path
import tempfile
from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_oil import CROSS, prepare as cross

OP = 'filter.render.relight'
BIG = (1091,527)


def jobs():
    settings = [dict(op=OP),dict(op=OP,intensity=0,ambient=0,warmth=100),
                dict(op=OP,angle=180,elevation=0,softness=1,ambient=0,intensity=100),
                dict(op=OP,angle=-180,elevation=90,warmth=-100,softness=100),
                dict(op=OP,angle=-72.5,elevation=26.5,softness=78.25,warmth=88.5,intensity=62),
                dict(op=OP,angle=0,ambient=100,warmth=100),
                dict(op=OP,angle=90,elevation=0,ambient=15,softness=100,intensity=93),
                dict(op=OP,angle=-90,ambient=35.5,softness=92,warmth=-58)]
    yield 'blank',[settings[0]]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7),(60,45)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for step in (settings[0],settings[4],settings[6]):
        yield 'cross',[step]
        yield 'big',[step]
        yield 'cross',[dict(op='select_rect',x0=33,y0=51,x1=202,y1=167),step]
        yield 'inset',[dict(op='filter.blur.boxBlur',radius=3),step]
    for replace in (False,True):
        for first,patch in [(settings[2],dict(softness=65)),(settings[3],dict(angle=45,warmth=30)),
                            (settings[4],dict(intensity=37.25)),(settings[7],dict(ambient=60,elevation=55))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        yield src,[settings[0],settings[4]]
        yield src,[dict(op='filter.stylize.solarize'),settings[6]]


def prepare(folder):
    cross(folder)
    Image.new('RGBA',detail.SIZE).save(folder/'blank.png')
    detail.run(folder,[dict(op='open',path='blank.png'),dict(op='save',path='blank.psd')])
    image = Image.new('RGBA',BIG)
    for y in range(BIG[1]):
        for x in range(BIG[0]):
            a = 0 if (x//59+y//41)%5 == 0 else 128 if x%11 else 255
            image.putpixel((x,y),((x+y)%256,(3*y)%256,(x*y)%256,a))
    image.save(folder/'big.png')
    detail.run(folder,[dict(op='open',path='big.png'),dict(op='save',path='big.psd')],size=BIG)


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=OP,**{k:v}) for k,lo,hi in [('angle',-180,180),('elevation',0,90),
                ('intensity',0,100),('ambient',0,100),('warmth',-100,100),('softness',1,100)]
                for v in (lo-1,hi+1)]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),
                   'cross':(CROSS,'cross.png'),'big':(BIG,'big.png')},raster=('pixels','cross','big','blank'),
                   retained=lambda steps: True)
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','cross','big','blank'):
            assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
