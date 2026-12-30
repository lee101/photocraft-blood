"""Compare RGB8 Oil Paint to the pinned engine and its PSD fallback."""
from pathlib import Path
import tempfile
from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

CROSS = (289,277)
OIL = 'filter.stylize.oilPaint'


def jobs():
    settings = [dict(op=OIL),dict(op=OIL,lighting=False),
                dict(op=OIL,stylization=.1,cleanliness=0,bristleDetail=0,scale=.1,angle=-180,shine=10),
                dict(op=OIL,stylization=10,cleanliness=10,scale=10,bristleDetail=10,angle=180,shine=10),
                dict(op=OIL,stylization=5.25,cleanliness=.9,scale=1.7,bristleDetail=.2,angle=12.5,shine=3.4),
                dict(op=OIL,cleanliness=.1,angle=90,shine=0),
                dict(op=OIL,stylization=7.2,cleanliness=4.1,scale=7,angle=-45,shine=8),
                dict(op=OIL,lighting=False,cleanliness=0,stylization=10)]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for step in (settings[0],settings[4],settings[7]):
        yield 'cross',[step]
    for replace in (False,True):
        for first,patch in [(settings[2],dict(lighting=False)),(settings[3],dict(bristleDetail=5.5,angle=0)),
                            (settings[4],dict(scale=.5,shine=9)),(settings[7],dict(cleanliness=7,stylization=.7))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        yield src,[settings[1],settings[0]]
        yield src,[dict(op='filter.stylize.solarize'),settings[4]]


def prepare(folder):
    inset(folder)
    # Four tiles: mix flat areas and sharp diagonal strokes across both seams.
    w,h = CROSS
    image = Image.new('RGBA',CROSS)
    for y in range(h):
        for x in range(w):
            pixel = (45,90,145,255) if (x+y)%43 < 18 else (x%256,255-y%256,(x*y)%256,255)
            image.putpixel((x,y),pixel)
    image.save(folder/'cross.png')
    detail.run(folder,[dict(op='open',path='cross.png'),dict(op='save',path='cross.psd')],size=CROSS)


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=OIL,**{k:v}) for k,v in [('stylization',0),('cleanliness',11),('scale',0),
                                                ('bristleDetail',11),('angle',181),('shine',-1)]]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),
                               'cross':(CROSS,'cross.png')},raster=('pixels','cross'),
                   retained=lambda steps: True)
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','cross'):
            assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
