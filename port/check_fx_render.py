"""Compare seeded RGB8 render filters with pinned PhotoCraft, PSD and layered TIFF."""
from pathlib import Path
import tempfile
from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

CLOUDS = 'filter.render.clouds'
DIFF = 'filter.render.differenceClouds'
FIBERS = 'filter.render.fibers'
FIT = (384,256)


def jobs():
    colors = dict(foreground='#2155ec',background='#b1f32a')
    settings = [dict(op=CLOUDS,seed=1),dict(op=DIFF,seed=1),dict(op=FIBERS),
                dict(op=CLOUDS,seed=4294967295,**colors),dict(op=DIFF,seed=305419896,**colors),
                dict(op=FIBERS,variance=64,strength=1,seed=-1,**colors),
                dict(op=FIBERS,variance=1,strength=64,seed=-2147483648),
                dict(op=FIBERS,variance=26.75,strength=17.1,seed=42,foreground=[.1,.5,.6,.3]),
                dict(op=CLOUDS,seed=345,background=[.8,.2,.4,.5])]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7),(9,43)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for step in settings[3:6]:
        yield 'fit',[step]
    for step in settings[:3]:
        yield 'inset',[dict(op='filter.blur.boxBlur',radius=3),step]
    for step in (settings[0],settings[5]):
        yield 'blank',[step]
    for replace in (False,True):
        for first,patch in [(settings[3],dict(seed=7)),(settings[4],dict(seed=45,foreground='#d07901')),
                            (settings[5],dict(strength=37)),(settings[7],dict(variance=13,seed=-6))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        yield src,[settings[0],settings[4]]
        yield src,[settings[1],settings[5]]
        yield src,[settings[6],settings[1]]


def prepare(folder):
    inset(folder)
    Image.new('RGBA',detail.SIZE).save(folder/'blank.png')
    detail.run(folder,[dict(op='open',path='blank.png'),dict(op='save',path='blank.psd')])
    image = Image.new('RGBA',FIT,(65,97,215,130))
    image.save(folder/'fit.png')
    detail.run(folder,[dict(op='open',path='fit.png'),dict(op='save',path='fit.psd')],size=FIT)


def fresh_clouds(folder):
    for op in (CLOUDS,DIFF):
        seeds = []
        for params in ({},{'seed':0}):
            reply, = detail.run(folder,[dict(op='open',path='object.psd'),dict(op=op,**params),
                                        dict(op='save',path='fresh.png'),dict(op='save',path='fresh.psd')])
            seed = reply['filter']['seed']
            assert 0 < seed <= 4294967295 and seed not in seeds
            seeds.append(seed)
            detail.run(folder,[dict(op='open',path='object.psd'),dict(op=op,seed=seed),
                               dict(op='save',path='replay.png')])
            detail.run(folder,[dict(op='open',path='fresh.psd'),
                               dict(op='layer.smartObjects.setInterpolation',interpolation='bicubic'),
                               dict(op='save',path='reopen.png')])
            assert (folder/'fresh.png').read_bytes() == (folder/'replay.png').read_bytes() == (folder/'reopen.png').read_bytes()


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=FIBERS,**{key:value}) for key in ('variance','strength') for value in (0,65)]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)
    fresh_clouds(folder)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),
                               'fit':(FIT,'fit.png')},raster=('pixels','fit','blank'))
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','fit','blank'):
            assert b'openShopFiltersV1' not in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
