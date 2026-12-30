"""Check RGB8 Video filters against the pinned PhotoCraft session."""
from pathlib import Path
import tempfile

from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

FIELD = 'filter.video.deInterlace'
NTSC = 'filter.video.ntscColors'
SIGNAL = (256,256)


def jobs():
    for step in [dict(op=FIELD),dict(op=NTSC)]+[
            dict(op=FIELD,eliminate=parity,createBy=method)
            for parity in ('oddFields','evenFields')
            for method in ('interpolation','duplication')]:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for height in (1,2,3,4,5,6,29,34):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=54,y1=6+height),step]
    for src in ('pixels','object'):
        yield src,[dict(op=NTSC),dict(op=FIELD),dict(op=NTSC)]
    for replace in (False,True):
        for patch in (dict(eliminate='oddFields'),dict(createBy='interpolation')):
            yield 'object',[dict(op=FIELD,eliminate='evenFields',createBy='duplication'),
                            dict(op=detail.EDIT,params=patch,replace=replace)]
    yield 'signal',[dict(op=NTSC)]


def prepare(folder):
    inset(folder)
    image = Image.new('RGB',SIGNAL)
    for x in range(256):
        for y in range(256):
            image.putpixel((x,y),((x,y,0),(0,x,y),(y,0,x),(x,255,y))[y%4])
    image.save(folder/'signal.png')
    detail.run(folder,[dict(op='open',path='signal.png'),dict(op='save',path='signal.psd')])


def private(steps):
    return any(step['op'] == FIELD for step in steps)


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=FIELD,eliminate='bad'),dict(op=FIELD,createBy='bad'),
               dict(op=NTSC,target={'color':0}),dict(op=NTSC,target={'colors':[1]})]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    images = {'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),'signal':(SIGNAL,'signal.png')}
    detail.compare(folder,jobs,images,raster=('pixels','signal'),retained=private)
    for i,(src,steps) in enumerate(jobs()):
        if src not in ('pixels','signal'):
            assert private(steps) == (b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes()),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
