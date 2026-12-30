"""Compare the measured RGB8 Lens Flare profiles and PSD/TIFF edits to PhotoCraft."""
from pathlib import Path
import tempfile
from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

OP = 'filter.render.lensFlare'
FIT = (384,256)


def jobs():
    yield 'object',[dict(op=OP)]
    for lens in ('zoom','prime35','prime105','moviePrime'):
        for brightness in (10,33,50,75,100,118.25,125,150,175,200,230,300):
            step = dict(op=OP,lens=lens,brightness=brightness,centerX=.28,centerY=.64)
            yield 'object',[step]
            yield 'pixels',[step]
        for x,y in ((.5,.5),(-.1,.7),(1.05,.3),(5,-5)):
            step = dict(op=OP,lens=lens,brightness=137,centerX=x,centerY=y)
            yield 'inset',[step]
        for b in (100,230):
            step = dict(op=OP,lens=lens,brightness=b,centerX=.37,centerY=.42)
            for src in ('fit','wide','masked'):
                yield src,[step]
            yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
            yield 'inset',[dict(op='filter.blur.boxBlur',radius=3),step]
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=54,y1=36),step]
            for replace in (False,True):
                yield 'object',[step,dict(op=detail.EDIT,replace=replace,params=dict(centerX=.9,brightness=151))]


def prepare(folder):
    inset(folder)
    Image.new('RGBA',FIT,(15,30,47,255)).save(folder/'fit.png')
    detail.run(folder,[dict(op='open',path='fit.png'),dict(op='save',path='fit.psd')],size=FIT)


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=OP,brightness=b) for b in (9,301)] + [dict(op=OP,lens='invalid')]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),
                               'fit':(FIT,'fit.png')},raster=('pixels','fit'))
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','fit'):
            assert b'openShopFiltersV1' not in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
