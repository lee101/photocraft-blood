"""Compare seeded Pixelate filters with pinned PhotoCraft, including PSD seed loss."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

CRYSTAL = 'filter.pixelate.crystallize'
POINT = 'filter.pixelate.pointillize'
MEZZO = 'filter.pixelate.mezzotint'
TYPES = ('fineDots','mediumDots','grainyDots','coarseDots','shortLines','mediumLines',
         'longLines','shortStrokes','mediumStrokes','longStrokes')


def jobs():
    for name in TYPES:
        for src in ('pixels','object','wide'):
            yield src,[dict(op=MEZZO,type=name,seed=4294967295)]
    for step in (dict(op=CRYSTAL),dict(op=POINT),dict(op=MEZZO),
                 dict(op=MEZZO,type='shortStrokes',seed=37),
                 dict(op=CRYSTAL,cellSize=3,seed=1),dict(op=CRYSTAL,cellSize=4.8,seed=4294967295),
                 dict(op=CRYSTAL,cellSize=300,seed=9881),dict(op=POINT,cellSize=300,seed=91),
                 dict(op=POINT,cellSize=3,background='#e32704',seed=4294967295),
                 dict(op=POINT,cellSize=4.8,seed=12,background=[.24,.3,.9,.6]),
                 dict(op=POINT,cellSize=13,background=[.7,.9,.25])):
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for replace in (False,True):
        for first,patch in [(dict(op=CRYSTAL,cellSize=7,seed=72),dict(cellSize=9)),
                            (dict(op=MEZZO,type='mediumLines',seed=17),dict(type='longStrokes')),
                            (dict(op=POINT,cellSize=8,seed=95,background='#cda487'),dict(cellSize=6)),
                            (dict(op=POINT,cellSize=3),dict(background='#bb0011',seed=10))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('object','pixels'):
        for size in (-5,2,301,1e300):
            yield src,[dict(op=CRYSTAL,cellSize=size)]
        yield src,[dict(op=CRYSTAL,cellSize=7),dict(op=CRYSTAL)]
        yield src,[dict(op=CRYSTAL,cellSize=8,seed=4),dict(op=MEZZO,type='grainyDots'),dict(op=POINT)]
        yield src,[dict(op=POINT,cellSize=4),dict(op=CRYSTAL,cellSize=7)]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=MEZZO,type='bad'),dict(op=POINT,cellSize=2),dict(op=POINT,cellSize=301)]
    detail.fixture(folder,reuse_inputs,jobs,invalid,inset)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')})
    for i,(src,_) in enumerate(jobs()):
        if src != 'pixels':
            assert b'openShopFiltersV1' not in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
