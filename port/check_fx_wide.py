"""Compare Gaussian, Box and Shape Blur over the PhotoCraft radius ranges."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture

GAUSSIAN = 'filter.blur.gaussianBlur'
BOX = 'filter.blur.boxBlur'
SHAPE = 'filter.blur.shapeBlur'
SHAPES = ('circle','ring','square','diamond','triangle','hexagon','star','heart','cross')


def jobs():
    for op,radii in [(GAUSSIAN,[.1,.15,.3,.333,.5,.66,.75,.99,1,1.25,1.8,3.25,4,4.01,4.5,
                                5.25,7.5,13.25,64,64.1,255.75,512.5,999,1000]),
                     (BOX,[.9,2001,1,1.75,2.5,3.5,4.99,5,5.25,16,64,64.99,65,132.5,500,999,1000,1999.9,2000])]:
        for src in ('pixels','object'):
            yield src,[dict(op=op)]
            for r in radii:
                yield src,[dict(op=op,radius=r)]
        for r in [radii[1],radii[-2],radii[-1]]:
            yield 'wide',[dict(op=op,radius=r)]
            yield 'masked',[dict(op=op,radius=r)]
        first = dict(op=op,radius=2.5)
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
        for replace in (False,True):
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=dict(radius=85.5))]
    for shape in SHAPES:
        for r in (5,9.5,17,45.25):
            for src in ('object','pixels'):
                yield src,[dict(op=SHAPE,shape=shape,radius=r)]
    for src in ('object','pixels','wide'):
        yield src,[dict(op=SHAPE)]
    for shape in ('ring','triangle','heart'):
        yield 'object',[dict(op=SHAPE,radius=1000,shape=shape)]
    first = dict(op=SHAPE,radius=7.5,shape='star')
    yield 'object',[first,dict(op=detail.EDIT,params=dict(shape='ring'))]
    yield 'object',[first,dict(op=detail.EDIT,params=dict(radius=11.5),replace=True)]
    yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
    yield 'object',[dict(op=BOX,radius=5),first,dict(op=GAUSSIAN,radius=.25)]
    yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
    for contours in [
        [dict(knots=[[0,0],[7,1],[4,8]])],
        [dict(knots=[[0,0],[8,0],[8,10],[0,10]]),
         dict(op='subtract',knots=[[2,2],[5,2],[5,6],[2,6]])],
        [dict(knots=[{'anchor':[0,0],'out':[0,10]},
                     {'anchor':[10,10],'in':[7,10]},[10,0]])],
    ]:
        for r in (5,7.5,20):
            step = dict(op=SHAPE,radius=r,shapePath=dict(subpaths=contours))
            for src in ('pixels','object'):
                yield src,[step]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=GAUSSIAN,radius=.09),dict(op=GAUSSIAN,radius=1001),
               dict(op=SHAPE,radius=4),dict(op=SHAPE,radius=1001),dict(op=SHAPE,shape='banana')]
    detail.fixture(folder,reuse_inputs,jobs,invalid)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png')})
    for i,(src,steps) in enumerate(jobs()):
        if src == 'pixels' or not any(step['op'] == SHAPE for step in steps):
            continue
        assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes()
        assert b'openShopFiltersV1' not in (folder/f'{i}.ref.psd').read_bytes()
        # The upstream reader can display the full cached result despite
        # not retaining the Shape Blur entry on its next re-render.
        assert (folder/f'{i}.cache.rgba').read_bytes() == (folder/f'{i}.live.rgba').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
