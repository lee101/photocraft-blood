"""Compare RGB8 Custom convolution and HSB/HSL with the pinned engine."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

CUSTOM = 'filter.other.custom'
HSB = 'filter.other.hsbHsl'
SHARP = [0]*7+[-1,0,0,0,-1,5,-1,0,0,0,-1]+[0]*7


def settings():
    yield dict(op=CUSTOM)
    for kernel,scale,offset in (
        ([],1,30),([1],1,0),([1,-1],1,128),([0]*24+[1],1,0),
        (SHARP,1,0),([1]*25,25,0),([1]*25,17,-22),([0]*12+[3],7,40),
        ([999]*25,9999,1),([999,-999]*13,11,50),([-9]*25,250,255),
        ([0]*12+[7500],32,-9999),([-1001]*25,500,9999),
        ([.5]*25,12.5,0),([-.33,1.75],1,.5),(SHARP,4.2,50.25)):
        yield dict(op=CUSTOM,kernel=kernel,scale=scale,offset=offset)
    yield dict(op=HSB)
    for source in ('rgb','hsb','hsl'):
        for output in ('rgb','hsb','hsl'):
            yield dict(op=HSB,inputMode=source,rowOrder=output)


def jobs():
    for src in ('pixels','object'):
        for step in settings():
            yield src,[step]
    for first,patch in (
        (dict(op=CUSTOM,kernel=SHARP,offset=4),dict(scale=3)),
        (dict(op=CUSTOM,kernel=[1]*25,scale=25),dict(kernel=[0]*12+[3],offset=-21)),
        (dict(op=CUSTOM,kernel=[.25]*25,scale=6.25),dict(scale=4)),
        (dict(op=HSB,inputMode='rgb',rowOrder='hsl'),dict(inputMode='hsb')),
        (dict(op=HSB,inputMode='hsb',rowOrder='rgb'),dict(rowOrder='hsl'))):
        for src in ('wide','masked','inset'):
            yield src,[first]
        yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for replace in (False,True):
            yield 'object',[first,dict(op=detail.EDIT,params=patch,replace=replace)]
    yield 'object',[dict(op=HSB),dict(op=CUSTOM,kernel=SHARP),dict(op=HSB,inputMode='hsb',rowOrder='rgb')]


def private(steps):
    if any(step['op'] == HSB for step in steps):
        return True
    state = {}
    for step in steps:
        if step['op'] == CUSTOM:
            state = step.copy()
        if step['op'] == detail.EDIT:
            if step.get('replace'):
                state.clear()
            state.update(step['params'])
    values = [*state.get('kernel',[])[:25],state.get('scale',1),state.get('offset',0)]
    return any(v != int(v) for v in values)


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=CUSTOM,scale=0),dict(op=CUSTOM,scale=10000),dict(op=CUSTOM,offset=-10000),
               dict(op=HSB,inputMode='lab'),dict(op=HSB,rowOrder='bad'),
               dict(op=HSB,target='mask'),dict(op=HSB,target={'color':0}),dict(op=HSB,target={'colors':[1]})]
    detail.fixture(folder,reuse_inputs,jobs,invalid,inset)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')},retained=private)
    for i,(src,steps) in enumerate(jobs()):
        if src != 'pixels':
            assert private(steps) == (b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes()),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
