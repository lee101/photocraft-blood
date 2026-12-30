"""Check ellipse, polar and periodic displacement maps against PhotoCraft."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

WAVE = 'filter.distort.wave'
TWIRL, PINCH, SPHERE, POLAR, RIPPLE = (
    'filter.distort.'+name for name in ('twirl','pinch','spherize','polarCoordinates','ripple')
)


def jobs():
    for src in ('pixels','object'):
        for op in (TWIRL,PINCH,SPHERE,POLAR,RIPPLE):
            yield src,[dict(op=op)]
        for angle in (-999,-35.5,0,90,360,999):
            yield src,[dict(op=TWIRL,angle=angle)]
        for amount in (-100,-10.5,0,55,100):
            yield src,[dict(op=PINCH,amount=amount)]
            for mode in ('normal','horizontalOnly','verticalOnly'):
                yield src,[dict(op=SPHERE,amount=amount,mode=mode)]
        yield src,[dict(op=POLAR,mode='polarToRectangular')]
        for size in ('small','medium','large'):
            for amount in (-999,-55.5,0,100,999):
                yield src,[dict(op=RIPPLE,size=size,amount=amount)]
    for first,change in (
        (dict(op=TWIRL,angle=-240),dict(angle=31)),
        (dict(op=PINCH,amount=-69),dict(amount=94)),
        (dict(op=SPHERE,amount=-91,mode='horizontalOnly'),dict(mode='verticalOnly')),
        (dict(op=SPHERE,amount=100),dict(amount=23)),
        (dict(op=POLAR),dict(mode='polarToRectangular')),
        (dict(op=POLAR,mode='polarToRectangular'),dict(mode='rectangularToPolar')),
        (dict(op=RIPPLE,amount=137,size='large'),dict(size='small')),
    ):
        for src in ('wide','masked','inset'):
            yield src,[first]
        yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for replace in (True,False):
            yield 'object',[first,dict(op=detail.EDIT,params=change,replace=replace)]
    yield 'object',[dict(op=TWIRL),dict(op=SPHERE),dict(op=PINCH),dict(op=POLAR),dict(op=RIPPLE)]
    for src in ('pixels','object'):
        yield src,[dict(op=WAVE)]
        for shape in ('sine','triangle','square'):
            for edge in ('wrap','repeat'):
                for n,seed in ((1,1),(7,4294967295),(64,9483),(999,87)):
                    yield src,[dict(op=WAVE,type=shape,undefinedAreas=edge,generators=n,
                                    wavelengthMin=2.5,wavelengthMax=47.5,amplitudeMin=1,
                                    amplitudeMax=90,seed=seed)]
        yield src,[dict(op=WAVE,generators=1000,wavelengthMin=0,wavelengthMax=1001,amplitudeMin=-1,amplitudeMax=1000)]
        yield src,[dict(op=WAVE,generators=-1,wavelengthMin=1001,wavelengthMax=0,amplitudeMin=1000,amplitudeMax=0)]
        yield src,[dict(op=WAVE,generators=3.6)]
    wave = dict(op=WAVE,type='triangle',seed=999,amplitudeMin=69,amplitudeMax=7)
    for src in ('wide','masked','inset'):
        yield src,[wave]
    yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),wave]
    for replace in (True,False):
        yield 'object',[wave,dict(op=detail.EDIT,params=dict(type='square',generators=4),replace=replace)]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=TWIRL,angle=-1000),dict(op=PINCH,amount=101),dict(op=SPHERE,mode='bad'),
               dict(op=POLAR,mode='bad'),dict(op=RIPPLE,size='bad'),dict(op=RIPPLE,amount=1000)]
    invalid += [dict(op=WAVE,type='bad'),dict(op=WAVE,undefinedAreas='bad')]
    detail.fixture(folder,reuse_inputs,jobs,invalid,inset)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')})


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
