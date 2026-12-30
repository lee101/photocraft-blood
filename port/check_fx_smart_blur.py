"""PhotoCraft Smart Blur, Average, Blur and Blur More interoperability tests."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture

SMART = 'filter.blur.smartBlur'
FIXED = ['filter.blur.'+name for name in ('average','blur','blurMore')]


def jobs():
    for op in [*FIXED,SMART]:
        for src in ('object','pixels','masked','wide'):
            yield src,[dict(op=op)]
        yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),dict(op=op)]
        yield 'object',[dict(op=op),dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
    for quality in ('low','medium','high'):
        for mode in ('normal','edgeOnly','overlayEdge'):
            for radius,threshold in [(.1,.1),(.5,75),(1,100),(2.5,25.5),(8,65),(14.5,85),(100,100)]:
                step = dict(op=SMART,radius=radius,threshold=threshold,quality=quality,mode=mode)
                yield 'object',[step]
                yield 'pixels',[step]
            yield 'wide',[dict(op=SMART,radius=36.5,threshold=100,quality=quality,mode=mode)]
    first = dict(op=SMART,radius=7.5,threshold=50.75,quality='medium',mode='overlayEdge')
    for replace in (False,True):
        for params in [dict(mode='edgeOnly'),dict(quality='low',radius=16),dict(threshold=.5)]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=params)]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=SMART,quality='draft'),dict(op=SMART,mode='edges'),
               dict(op=SMART,radius=0),dict(op=SMART,radius=101),
               dict(op=SMART,threshold=0),dict(op=SMART,threshold=101)]
    detail.fixture(folder,reuse_inputs,jobs,invalid)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png')})


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
