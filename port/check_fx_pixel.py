"""RGB8 Pixelate workflows, exact comparisons against pinned PhotoCraft."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

MOSAIC = 'filter.pixelate.mosaic'
FACET = 'filter.pixelate.facet'
FRAGMENT = 'filter.pixelate.fragment'
SCREEN = 'filter.pixelate.colorHalftone'


def jobs():
    for step in [dict(op=FACET),dict(op=FRAGMENT),dict(op=MOSAIC),dict(op=SCREEN),
                 dict(op=MOSAIC,cellSize=2),dict(op=MOSAIC,cellSize=4.5),dict(op=MOSAIC,cellSize=200),
                 dict(op=SCREEN,maxRadius=4,channel1=-45,channel2=0,channel3=360,channel4=-360),
                 dict(op=SCREEN,maxRadius=127),dict(op=SCREEN,maxRadius=9.3,channel1=24,channel2=-137)]:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for replace in (False,True):
        for initial,patch in [(dict(op=MOSAIC,cellSize=3.2),dict(cellSize=13)),
                              (dict(op=SCREEN,maxRadius=5,channel1=-10),dict(channel2=120,channel4=10)),
                              (dict(op=SCREEN,channel3=0),dict(maxRadius=6))]:
            yield 'object',[initial,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        yield src,[dict(op=FRAGMENT),dict(op=FACET),dict(op=MOSAIC,cellSize=7),dict(op=SCREEN)]
        yield src,[dict(op=SCREEN,maxRadius=8.5,channel1=500,channel2=20.2,channel3=-349.7)]
        yield src,[dict(op=MOSAIC,cellSize=3.4)]
    for ops in ((FRAGMENT,FACET),(FRAGMENT,FACET,MOSAIC),(FACET,SCREEN),
                (SCREEN,FACET),(SCREEN,SCREEN),(MOSAIC,SCREEN),(FACET,FACET)):
        yield 'object',[dict(op=op) for op in ops]
    for radius in (1,128,5.49,5.51):
        yield 'pixels',[dict(op=SCREEN,maxRadius=radius)]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=MOSAIC,cellSize=1),dict(op=MOSAIC,cellSize=201),
               dict(op=SCREEN,maxRadius=3),dict(op=SCREEN,maxRadius=128),
               dict(op=SCREEN,channel4=10001)]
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
