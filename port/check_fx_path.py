"""Compare Path Blur and Spin Blur with the live PhotoCraft engine and retained smart edits."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture

from check_fx_gallery import prepare

PATH = 'filter.blurGallery.pathBlur'
SPIN = 'filter.blurGallery.spinBlur'


def jobs():
    first = dict(op=PATH,speed=12.5,startX=.23,startY=.2,endX=.45,endY=.8,taper=63)
    curved = dict(points=[[.15,.32],[.43,.11],[.75,.8],[.95,.5]],speed=29.5,taper=47)
    cross = dict(points=[[.12,.74],[.87,.13]],speed=8,taper=95)
    for src in ('object','pixels'):
        yield src,[dict(op=PATH)]
        for speed in (0,.25,.5,.51,1,3,8,16,32,99.5,500):
            yield src,[dict(op=PATH,speed=speed)]
            yield src,[dict(first,speed=speed)]
        for taper in (0,.1,20,50,100):
            yield src,[dict(first,taper=taper)]
            yield src,[dict(op=PATH,taper=taper,startX=.5,endX=.5,startY=1,endY=0)]
        for paths in ([],[{}],[dict(points=[])],[dict(points=[[0,0]])],
                      [dict(points=[[.43,.12],[.43,.12]])],[curved],[cross,curved],
                      [dict(points=[[1,1],[0,0]],speed=750,taper=0)]):
            yield src,[dict(op=PATH,paths=paths)]
    for src in ('wide','masked','inset'):
        for space in ('canvas','object'):
            yield src,[dict(first,pinSpace=space)]
            yield src,[dict(op=PATH,paths=[curved,cross],pinSpace=space)]
    for replace in (True,False):
        for params in (dict(speed=13,taper=12),dict(paths=[cross,curved])):
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=params)]
    yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
    yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
    yield 'object',[dict(op='filter.blurGallery.irisBlur'),first,dict(op='filter.blur.boxBlur',radius=3)]


    spin = dict(op=SPIN,centerX=.4,centerY=.65,radiusX=.62,radiusY=.43,angle=32.5,blurAngle=104.5)
    for src in ('object','pixels'):
        yield src,[dict(op=SPIN)]
        for angle in (0,.1,1,15,45,90,103,127.5,180,270,359.5,360):
            yield src,[dict(op=SPIN,blurAngle=angle)]
            yield src,[dict(spin,blurAngle=angle)]
        for pins in ([{}],[dict(blurAngle=361,angle=-721)],[
                dict(x=.32,y=.5,radiusX=.43,radiusY=.42,blurAngle=9),
                dict(x=.62,y=.5,blurAngle=200)]):
            yield src,[dict(op=SPIN,pins=pins)]
    for src in ('wide','masked','inset'):
        for space in ('canvas','object'):
            yield src,[dict(spin,pinSpace=space)]
    for replace in (False,True):
        yield 'object',[spin,dict(op=detail.EDIT,replace=replace,params=dict(blurAngle=300))]
    yield 'object',[spin,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
    yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),spin]
    yield 'object',[first,spin]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=PATH,speed=-1),dict(op=PATH,taper=101),dict(op=PATH,endY=1.1)]
    invalid += [dict(op=SPIN,blurAngle=361),dict(op=SPIN,radiusX=0)]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')})
    for i,(src,steps) in enumerate(jobs()):
        if src == 'pixels':
            continue
        assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes()
        assert b'openShopFiltersV1' not in (folder/f'{i}.ref.psd').read_bytes()
        # The upstream reader can display the full cached result despite
        # not retaining the Blur Gallery entry on its next re-render.
        assert (folder/f'{i}.cache.rgba').read_bytes() == (folder/f'{i}.live.rgba').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
