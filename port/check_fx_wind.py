"""Seeded RGB8 Diffuse and Wind against the pinned PhotoCraft engine."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_stylize import prepare as levels
from PIL import Image

DIFFUSE = 'filter.stylize.diffuse'
WIND = 'filter.stylize.wind'


def jobs():
    settings = [dict(op=DIFFUSE),dict(op=WIND)]
    settings += [dict(op=DIFFUSE,mode=mode,seed=4294967295)
                 for mode in ('normal','darkenOnly','lightenOnly','anisotropic')]
    settings += [dict(op=WIND,method=method,direction=side,seed=37)
                 for method in ('wind','blast','stagger') for side in ('fromLeft','fromRight')]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset','levels','runs'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for step in settings[6:]:
        yield 'runs',[dict(op='select_rect',x0=8,y0=5,x1=50,y1=41),step]
    for replace in (False,True):
        for first,patch in [(settings[4],dict(mode='anisotropic')),(settings[5],dict(seed=7)),
                            (settings[8],dict(direction='fromRight')),(settings[10],dict(method='blast'))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        yield src,[settings[2],settings[7]]
        yield src,[settings[11],settings[5]]


def prepare(folder):
    levels(folder)
    im = Image.new('RGBA',detail.SIZE)
    for y in range(im.height):
        for x in range(im.width):
            # Long equal-brightness runs, one- and two-level drops, and alpha edges.
            v = (245,244,242,190,20,35,20,248)[x//8]
            alpha = (0,128,255)[(x//16)%3] if y%2 else 255
            im.putpixel((x,y),(v+x%8,v-x%8,v,alpha))
    im.save(folder/'runs.png')
    detail.run(folder,[dict(op='open',path='runs.png'),dict(op='save',path='runs.psd')])


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=DIFFUSE,mode='bad'),dict(op=WIND,method='bad'),dict(op=WIND,direction='bad')]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')},
                   raster=('pixels','levels','runs'))
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','levels','runs'):
            assert b'openShopFiltersV1' not in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
