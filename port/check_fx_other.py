"""Verify Minimum, Maximum and Offset against the pinned RGB8 engine."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

MIN = 'filter.other.minimum'
MAX = 'filter.other.maximum'
OFFSET = 'filter.other.offset'


def jobs():
    for src in ('pixels','object'):
        for op in (MIN,MAX):
            yield src,[dict(op=op)]
            for preserve in ('squareness','roundness'):
                for radius in (-2,.2,.75,1,1.5,2,2.5,4.9,7,16,31):
                    yield src,[dict(op=op,preserve=preserve,radius=radius)]
            yield src,[dict(op=op,radius=501)]
        yield src,[dict(op=OFFSET)]
        for edge in ('wrap','repeat','transparent'):
            for x,y in ((1,0),(0,-1),(-30,25),(73,-57),(-2147483648,2147483647),(3.5,-4.5)):
                yield src,[dict(op=OFFSET,horizontal=x,vertical=y,undefinedAreas=edge)]
    for first in (dict(op=MIN,radius=3),dict(op=MAX,radius=3),
                  dict(op=MIN,radius=5,preserve='roundness'),dict(op=MAX,radius=5,preserve='roundness'),
                  *(dict(op=OFFSET,horizontal=-5,vertical=7,undefinedAreas=e)
                    for e in ('wrap','repeat','transparent'))):
        for src in ('wide','masked','inset'):
            yield src,[first]
        yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        patch = dict(horizontal=13) if first['op'] == OFFSET else dict(radius=2.5)
        for replace in (False,True):
            yield 'object',[first,dict(op=detail.EDIT,params=patch,replace=replace)]
    yield 'object',[dict(op=MIN,radius=2),dict(op=MAX,radius=4,preserve='roundness'),dict(op=OFFSET,horizontal=-9)]
    yield 'object',[dict(op=OFFSET,vertical=7),dict(op=MAX,radius=3)]
    for op in (MIN,MAX):
        for start,end in (('squareness','roundness'),('roundness','squareness')):
            yield 'object',[dict(op=op,radius=.5,preserve=start),dict(op=detail.EDIT,params=dict(preserve=end))]
        yield 'object',[dict(op=op,radius=10,preserve='roundness'),dict(op=op,radius=2)]
    for edge in ('transparent','repeat','wrap'):
        yield 'pixels',[dict(op='select_rect',x0=0,y0=0,x1=40,y1=24),
                        dict(op=OFFSET,horizontal=19,vertical=-40,undefinedAreas=edge)]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    detail.fixture(folder,reuse_inputs,jobs,[dict(op=MIN,preserve='bad'),dict(op=MAX,preserve='bad'),
                                              dict(op=OFFSET,undefinedAreas='bad')],inset)


def round_stage(steps):
    modes = []
    for step in steps:
        if step['op'] in (MIN,MAX):
            modes.append(step.get('preserve'))
        elif step['op'] == detail.EDIT and modes:
            default = None if step.get('replace') else modes[-1]
            modes[-1] = step['params'].get('preserve',default)
    return 'roundness' in modes


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')},retained=round_stage)
    for i,(src,steps) in enumerate(jobs()):
        if src == 'pixels':
            continue
        private = round_stage(steps)
        assert private == (b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes()),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
