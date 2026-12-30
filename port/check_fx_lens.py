"""Compare Lens Blur with the live PhotoCraft engine and retained smart edits."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture

LENS = 'filter.blur.lensBlur'


RASTER = ('pixels','layer','channel')


def prepare(folder):
    region = dict(op='select_rect',x0=13,y0=9,x1=50,y1=36)
    for src,dest in [('object','smartMask'),('pixels','layer')]:
        detail.run(folder,[dict(op='open',path=src+'.psd'),region,
                           dict(op='layer.layerMask.revealSelection'),dict(op='save',path=dest+'.psd')])
    detail.run(folder,[dict(op='open',path='pixels.psd'),region,
                       dict(op='channel.new',name='Depth',fill='selection'),dict(op='save',path='channel.psd')])


def jobs():
    for src in ('object','pixels'):
        yield src,[dict(op=LENS)]
        for shape in ('triangle','square','pentagon','hexagon','heptagon','octagon'):
            for radius,rotation,curve in [(10,0,0),(11.75,28.1,18.5),(24,90,0),(13,360,100)]:
                yield src,[dict(op=LENS,shape=shape,radius=radius,rotation=rotation,bladeCurvature=curve)]
        for r in (0,.25,.5,1,1.5,4.5,7,55,100):
            yield src,[dict(op=LENS,radius=r)]
            yield src,[dict(op=LENS,radius=r,depthMap='transparency',invert=True,focalDistance=33.5)]
        for d in ('none','transparency','layerMask'):
            yield src,[dict(op=LENS,depthMap=d,brightness=80,threshold=123,focalDistance=127)]
        for dist in ('gaussian','uniform'):
            for mono in (True,False):
                for seed in (0,4294967295):
                    yield src,[dict(op=LENS,radius=5.5,noise=58,seed=seed,
                                    distribution=dist,monochromatic=mono)]
    first = dict(op=LENS,radius=7.5,shape='pentagon',brightness=14.5,threshold=105,
                 noise=7.5,seed=31,depthMap='transparency',focalDistance=199)
    for src in ('wide','masked'):
        yield src,[first]
        yield src,[dict(op=LENS,radius=100)]
    for replace in (False,True):
        yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=dict(radius=12.25,shape='square'))]
    yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
    yield 'object',[dict(op='filter.blur.shapeBlur'),first,dict(op='filter.blur.boxBlur',radius=2)]
    yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]

    for invert in (True,False):
        for src in ('smartMask','layer'):
            yield src,[dict(op=LENS,radius=10,depthMap='layerMask',invert=invert,focalDistance=51)]
        for channel in ('Depth',0):
            yield 'channel',[dict(op=LENS,radius=10,depthMap='channel',depthChannel=channel,invert=invert)]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=LENS,depthMap='channel'),dict(op=LENS,depthMap='channel',depthChannel=7)]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png')},RASTER)
    for i,(src,steps) in enumerate(jobs()):
        if src in RASTER or not any(step['op'] == LENS for step in steps):
            continue
        assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes()
        assert b'openShopFiltersV1' not in (folder/f'{i}.ref.psd').read_bytes()
        # The upstream reader can display the full cached result despite
        # not retaining the Lens Blur entry on its next re-render.
        assert (folder/f'{i}.cache.rgba').read_bytes() == (folder/f'{i}.live.rgba').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
