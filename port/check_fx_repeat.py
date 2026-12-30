"""Check Last Filter replay against the pinned engine, not just a duplicate Blood call."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx_distort import prepare
from check_fx import oracle

LAST = 'filter.lastFilter'
KEY = 'filter.other.colorToAlpha'
DENOISE = 'filter.noise.reduceNoise'


def jobs():
    settings = [
        dict(op='filter.blur.boxBlur',radius=3),
        dict(op='filter.blur.gaussianBlur',radius=2.25),
        dict(op='filter.blur.motionBlur',distance=7,angle=-33),
        dict(op='filter.blur.average'),
        dict(op='filter.pixelate.mosaic',cellSize=7),
        dict(op='filter.other.highPass',radius=1.5),
        dict(op='filter.noise.median',radius=3),
        dict(op='filter.sharpen.sharpen'),
        dict(op=detail.UNSHARP,radius=1.5,amount=85,threshold=7),
        dict(op=detail.SMART,radius=2.25,amount=128,reduceNoise=40),
        dict(op='filter.stylize.solarize'),
        dict(op='filter.stylize.findEdges'),
        dict(op='filter.distort.twirl',angle=36),
        dict(op=KEY,color='#3959c9',transparencyThreshold=.05,opacityThreshold=.75),
        dict(op=DENOISE,strength=5.25,reduceColorNoise=33.75),
    ]
    for step in settings:
        for src in ('pixels','object','masked'):
            yield src,[step,dict(op=LAST)]
        yield 'pixels',[step,dict(op='select.rect',x=8,y=9,width=35,height=26,feather=2),dict(op=LAST)]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.45,blend='multiply'),
                        dict(op=LAST,radius=99,amount=88),dict(op=LAST)]
    for src in ('pixels','object'):
        for step in settings[:3]:
            yield src,[settings[4],step,dict(op=LAST)]
    yield 'object',[settings[1],dict(op=detail.EDIT,params=dict(radius=4.5)),dict(op=LAST)]
    yield 'pixels',[settings[13],dict(op=LAST,target='pixels')]


    # Exercise every other named filter, including stochastic and mapped stages.
    for group, names in {
        'blur': 'lensBlur shapeBlur blur blurMore smartBlur radialBlur surfaceBlur',
        'blurGallery': 'tiltShift irisBlur spinBlur pathBlur fieldBlur',
        'distort': 'wave pinch spherize polarCoordinates ripple shear zigZag displace',
        'sharpen': 'sharpenEdges sharpenMore',
        'noise': 'addNoise dustAndScratches despeckle',
        'render': 'clouds differenceClouds lensFlare lightingEffects relight fibers',
        'stylize': 'emboss oilPaint extrude tiles wind diffuse traceContour',
        'pixelate': 'crystallize mezzotint pointillize fragment facet colorHalftone',
        'video': 'deInterlace ntscColors',
        'other': 'custom hsbHsl minimum maximum offset',
    }.items():
        for name in names.split():
            step = dict(op=f'filter.{group}.{name}')
            if name in ('clouds','differenceClouds','fibers','addNoise','wave'):
                step.update(seed=1234567)
            if name == 'offset':
                step.update(horizontal=7,vertical=-3)
            if name == 'displace':
                step.update(mapPath='map.png')
            for src in ('pixels','object'):
                yield src,[step,dict(op=LAST)]


def fixture(folder,reuse_inputs=False):
    detail.fixture(folder,reuse_inputs,jobs,[dict(op=LAST)],prepare)


def compare(folder):
    private = {KEY,DENOISE,'filter.render.lightingEffects','filter.render.relight',
               'filter.stylize.oilPaint','filter.video.deInterlace','filter.other.hsbHsl'}
    detail.compare(folder,jobs,strict=True,retained=lambda steps: any(s['op'] in private for s in steps))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
