"""RGB8 Extrude against the pinned reference, including PSD and TIFF edits."""
from pathlib import Path
import tempfile
from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

BAND = (1153,961)
EXTRUDE = 'filter.stylize.extrude'


def jobs():
    settings = [dict(op=EXTRUDE),dict(op=EXTRUDE,size=255,depth=255),
                dict(op=EXTRUDE,size=2,depth=1,seed=4294967295),
                dict(op=EXTRUDE,type='pyramids',size=3.5,depth=75.25,seed=29),
                dict(op=EXTRUDE,size=6.4,depth=254.5,depthMode='levelBased',solidFrontFaces=True),
                dict(op=EXTRUDE,size=9,depth=171,maskIncompleteBlocks=True,seed=77)]
    settings += [dict(op=EXTRUDE,type=kind,depthMode=mode,size=7,depth=107,
                      maskIncompleteBlocks=mask,solidFrontFaces=mask,seed=398)
                 for kind in ('pyramids','blocks') for mode in ('levelBased','random')
                 for mask in (True,False)]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(10,7),(9,43)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    yield 'band',[dict(op=EXTRUDE,size=13,depth=237,seed=87)]
    for replace in (False,True):
        for first,patch in [(settings[3],dict(size=13)),(settings[4],dict(type='pyramids')),
                            (settings[6],dict(depthMode='random')),(settings[5],dict(depth=45.5,seed=7))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        for size,depth in ((1,256),(256,0),(12.5,51.5)):
            yield src,[dict(op=EXTRUDE,size=size,depth=depth)]
        yield src,[settings[4],settings[7]]
        yield src,[settings[8],settings[9]]
        yield src,[dict(op=EXTRUDE,size=2,depth=255,seed=71)]
        yield src,[dict(op=EXTRUDE,size=11.6,depth=82.3,depthMode='levelBased')]


def prepare(folder):
    inset(folder)
    # More than 2^20 pixels; the second depth strip starts inside a block.
    with Image.open(folder/'detail.png') as im:
        tiled = Image.new('RGBA',BAND)
        for y in range(0,BAND[1],im.height):
            for x in range(0,BAND[0],im.width):
                tiled.paste(im,(x,y))
        tiled.save(folder/'band.png')
    detail.run(folder,[dict(op='open',path='band.png'),dict(op='save',path='band.psd')])


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=EXTRUDE,type='bad'),dict(op=EXTRUDE,depthMode='bad')]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),
                               'band':(BAND,'band.png')},raster=('pixels','band'))
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','band'):
            assert b'openShopFiltersV1' not in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
