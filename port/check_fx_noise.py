"""Compare RGB8 rank filters and Despeckle with the pinned engine."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

MEDIAN = 'filter.noise.median'
DUST = 'filter.noise.dustAndScratches'
SPECK = 'filter.noise.despeckle'
ADD = 'filter.noise.addNoise'


def jobs():
    for src in ('pixels','object'):
        for op in (MEDIAN,DUST,SPECK):
            yield src,[dict(op=op)]
        for radius in (-1,1.49,1.5,2,3,4,5,8,16.5,35,64,501):
            yield src,[dict(op=MEDIAN,radius=radius)]
        for radius,threshold in ((-2,-1),(1,1),(1,12),(1,255),(1.5,4.5),(2,0),(2,50),
                                 (3.5,16.5),(5,10),(10,127),(21,256),(72,15),(502,32)):
            yield src,[dict(op=DUST,radius=radius,threshold=threshold)]
        yield src,[dict(op=DUST,radius=3,threshold=20),dict(op=MEDIAN,radius=5),dict(op=SPECK)]
    for first in (dict(op=MEDIAN,radius=7),dict(op=DUST,radius=4,threshold=28),dict(op=SPECK)):
        for src in ('wide','masked','inset'):
            yield src,[first]
        yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        if first['op'] != SPECK:
            for replace in (False,True):
                yield 'object',[first,dict(op=detail.EDIT,params=dict(radius=1.5),replace=replace)]
    for src in ('pixels','object'):
        yield src,[dict(op=ADD)]
        for dist in ('gaussian','uniform'):
            for mono in (True,False):
                for amount,seed in ((0,1),(.1,0),(10,7),(31.5,2147483647),(400,4294967295),(900,12)):
                    yield src,[dict(op=ADD,amount=amount,seed=seed,monochromatic=mono,distribution=dist)]
    edges = dict(op='filter.sharpen.sharpenEdges')
    for src in ('pixels','object','wide','masked','inset'):
        yield src,[edges]
    yield 'object',[edges,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
    yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),edges]
    first = dict(op=ADD,amount=20.5,seed=101,monochromatic=True,distribution='gaussian')
    for src in ('wide','masked','inset'):
        yield src,[first]
    yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
    yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
    for replace in (False,True):
        yield 'object',[first,dict(op=detail.EDIT,params=dict(seed=300),replace=replace)]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    detail.fixture(folder,reuse_inputs,jobs,[dict(op=ADD,distribution='bad')],inset)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')})


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
