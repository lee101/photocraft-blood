"""Exact RGB8 Stylize comparisons against the pinned PhotoCraft engine."""
from pathlib import Path
import tempfile
from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

EMBOSS = 'filter.stylize.emboss'
EDGES = 'filter.stylize.findEdges'
SOLAR = 'filter.stylize.solarize'
TRACE = 'filter.stylize.traceContour'


def jobs():
    for step in (dict(op=EMBOSS),dict(op=EDGES),dict(op=SOLAR),dict(op=TRACE),
                 dict(op=EMBOSS,angle=-180,height=100,amount=500),
                 dict(op=EMBOSS,angle=90,height=1,amount=1),
                 dict(op=EMBOSS,angle=12.8,height=4.4,amount=128.5),
                 dict(op=TRACE,level=127.5,edge='upper'),
                 dict(op=TRACE,level=32,edge='lower')):
        for src in ('pixels','object','masked','wide','inset','levels'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for edge in ('upper','lower'):
        for level in (0,1,127,127.004,127.006,128,254,255):
            yield 'levels',[dict(op=TRACE,level=level,edge=edge)]
    for src in ('pixels','object'):
        for angle in (-150,-90,-60,-30,0,30,60,120,150,180):
            yield src,[dict(op=EMBOSS,angle=angle,height=3,amount=175)]
        yield src,[dict(op=EDGES),dict(op=SOLAR),dict(op=TRACE,level=74)]
        yield src,[dict(op=EMBOSS),dict(op=EDGES),dict(op=EMBOSS,height=2)]
    for replace in (False,True):
        for first,patch in [(dict(op=EMBOSS,angle=-72,height=5,amount=240),dict(height=12)),
                            (dict(op=EMBOSS,height=10),dict(angle=-40.5,amount=56.5)),
                            (dict(op=TRACE,level=9),dict(edge='upper')),
                            (dict(op=TRACE,level=74,edge='upper'),dict(level=199))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]


def prepare(folder):
    inset(folder)
    im = Image.new('RGBA',detail.SIZE)
    for y in range(im.height):
        for x in range(im.width):
            level = (x+64*y)%256
            im.putpixel((x,y),(level,255-level,255 if y%3 else 0,0 if y%7 == 6 else 255))
    im.save(folder/'levels.png')
    detail.run(folder,[dict(op='open',path='levels.png'),dict(op='save',path='levels.psd')])


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=TRACE,level=-1),dict(op=TRACE,level=256),dict(op=TRACE,edge='bad')]
    invalid += [dict(op=EMBOSS,**{k:v}) for k,lo,hi in
                [('height',0,101),('angle',-181,181),('amount',0,501)] for v in (lo,hi)]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')},
                   raster=('pixels','levels'))
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','levels'):
            assert b'openShopFiltersV1' not in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
