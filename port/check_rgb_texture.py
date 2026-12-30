"""Round brush texture, transfer order and deterministic grain on RGB layers."""
import base64
import struct
from pathlib import Path
import tempfile

import check_rgb_fill
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    new = dict(op='layer.new.layer',name='Paper')
    stroke = dict(op='paint.stroke',points=[[6,11,.36],[69,45,.92]],size=21,
                  seed=7,color='#176bca')
    soft = dict(stroke,hardness=.4,flow=.68,opacity=.73)
    for settings in (dict(noise=True),dict(texture=dict(enabled=True)),
                     dict(texture=dict(enabled=False),noise=True,pressureSize=True)):
        yield ['alpha'],[dict(soft,brush=settings)],1
    samples = [0,65535,25000,700,43265,2341]
    packed = base64.b64encode(struct.pack('<6H',*samples)).decode()
    patterns = [dict(procedural=dict(style=style,size=23,seed=42))
                for style in ('paper','canvas','noise','dots','wash')]
    patterns.extend(dict(tile=dict(width=3,height=2,data=data))
                    for data in (packed,[v/65535 for v in samples]))
    for pattern in patterns:
        for each in (False,True):
            tex = dict(enabled=True,pattern=pattern,depth=.72,eachTip=each)
            yield ['alpha'],[dict(stroke,brush=dict(texture=tex))],1
            for scale,contrast in ((1.27,.21),(.59,-.18)):
                adjusted = dict(tex,scale=scale,brightness=.09,contrast=contrast,invert=True)
                pen = dict(noise=True,texture=adjusted,pressureSize=True,pressureOpacity=True)
                yield ['alpha'],[new,select,dict(soft,brush=pen)],1
    for mode in ('multiply','subtract','darken','overlay','colorDodge','colorBurn',
                 'linearBurn','hardMix','linearHeight','height'):
        for each in (False,True):
            tex = dict(enabled=True,pattern=patterns[0],depth=.14,eachTip=each,mode=mode)
            for base in (stroke,soft,dict(soft,erase=True),dict(soft,mode='multiply')):
                yield ['alpha'],[dict(base,brush=dict(texture=tex))],1
    for control in ('off','fade','penPressure'):
        for jitter in (0,.79):
            dynamic = dict(control=control,jitter=jitter,minimum=.14,fadeSteps=13)
            tex = dict(enabled=True,pattern=patterns[2],eachTip=True,depthJitter=dynamic)
            for settings in (dict(),dict(pressureSize=True),dict(pressureOpacity=True)):
                brush = dict(settings,texture=tex)
                yield ['alpha'],[dict(soft,brush=brush)],1
                yield ['alpha'],[dict(stroke,brush=brush,erase=True,smoothing=False)],1
    for size in (.4,1.3,2.5):
        for settings in (dict(noise=True),dict(texture=dict(enabled=True,pattern=patterns[4]))):
            brush = dict(settings,pressureSize=True)
            yield ['alpha'],[dict(stroke,brush=brush,erase=True,smoothing=False,
                                  points=[[24.25,22.75,size/21]])],1


def fixture(folder):
    check_rgb_fill.fixture(folder,cases)


def compare(folder):
    check_rgb_fill.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
