"""Tiles raster, Smart Filter and file interchange checks against pinned PhotoCraft."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

TILES = 'filter.stylize.tiles'


def jobs():
    settings = [dict(op=TILES),dict(op=TILES,count=1,maxOffset=99,seed=92),
                dict(op=TILES,count=99,maxOffset=1,fill='inverse'),
                dict(op=TILES,count=3.5,maxOffset=26.75,fill='foreground',foreground='#d07905',seed=41),
                dict(op=TILES,count=5,maxOffset=40,background=[.25,.8,.6,.5]),
                dict(op=TILES,count=9,maxOffset=6.1,fill='foreground',foreground=[.6,.25,.7,.3])]
    settings += [dict(op=TILES,count=7,maxOffset=99,seed=4294967295,fill=fill,
                      foreground='#c5f901',background='#b162aa')
                 for fill in ('background','foreground','inverse','unaltered')]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7),(9,43)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for replace in (False,True):
        for first,patch in [(settings[3],dict(count=13)),(settings[4],dict(background='#ff0090')),
                            (settings[6],dict(fill='foreground')),(settings[7],dict(maxOffset=45.5,seed=7))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    yield 'pixels',[dict(op=TILES,foreground='#xxx',fill='foreground')]
    yield 'pixels',[dict(op=TILES,background=[0,1])]
    for src in ('pixels','object'):
        for count,offset in ((1,1),(99,99),(8.49,4.99),(47,87.5)):
            yield src,[dict(op=TILES,count=count,maxOffset=offset)]
        yield src,[settings[4],settings[7]]
        yield src,[settings[8],settings[9]]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=TILES,fill='bad'),dict(op=TILES,count=0),dict(op=TILES,maxOffset=100),
               dict(op=TILES,count=100),dict(op=TILES,maxOffset=0)]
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
