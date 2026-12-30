"""Stylus axes, pose overrides, tilt scale and brush projection."""
from pathlib import Path
import tempfile

import check_rgb_fill
from check_fx import oracle


from check_rgb_sampled import bitmap


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    new = dict(op='layer.new.layer',name='Pen')
    stroke = dict(op='paint.stroke',size=19,spacing=.24,seed=37,color='#348acd',
                  points=[[8,12,.19],[23,39,.72],[45,8,.95],[69,34,.25]])
    soft = dict(stroke,hardness=.39,opacity=.73,flow=.61)
    pen = [[8,12,.19,22,34,350,0,.1],[23,39,.72,-53,23,10,0,.72],
           [45,8,.95,0,-69,128,0,.9],[69,34,.25,61,44,289,0,.28]]
    objects = [dict(zip(('x','y','pressure','tiltX','tiltY','rotation','time','wheel'),p)) for p in pen]
    tip = bitmap(13,7,False,True)
    for control in ('penTilt','rotation','stylusWheel'):
        axis = dict(control=control,minimum=.13,jitter=.2)
        shape = dict(enabled=True,angle=axis,roundness=axis)
        for brush in (dict(angle=24,roundness=.6,shapeDynamics=shape),dict(tip=tip,shapeDynamics=shape),
                      dict(shapeDynamics=dict(enabled=True,size=axis)),
                      dict(transfer=dict(enabled=True,opacity=axis,flow=axis)),
                      dict(scattering=dict(enabled=True,scatter=axis,count=4,countJitter=axis)),
                      dict(colorDynamics=dict(enabled=True,fgBg=axis,perTip=True)),
                      dict(texture=dict(enabled=True,eachTip=True,depthJitter=axis))):
            for smooth in (False,0,.29):
                yield ['alpha'],[dict(stroke,points=pen,brush=brush,smoothing=smooth)],1
                yield ['alpha'],[new,dict(soft,points=objects,brush=brush,smoothing=smooth)],1
    for pts in ([[9,8],[65,39]],pen,objects,[dict(x=24,y=22,tiltX=21,rotation=35)],
                [[9,8,1,0,0,0,0,1,0],[65,39,1,0,0,0,0,1,1]]):
        for flags in ({},dict(overrideTilt=True),dict(overrideTiltX=True,overridePressure=True),
                      dict(overrideTilt=True,overrideTiltY=False,overrideRotation=True)):
            pose = dict(enabled=True,tiltX=-23,tiltY=57,rotation=123,pressure=.42,**flags)
            for control in ('rotation','penTilt'):
                shape = dict(enabled=True,angle=dict(control=control),roundness=dict(control='penTilt'))
                brush = dict(pose=pose,shapeDynamics=shape,pressureSize=True,pressureOpacity=True)
                yield ['alpha'],[dict(stroke,brush=brush,points=pts)],1
    for projection,scale in ((False,.65),(False,2),(True,0),(True,1.5)):
        shape = dict(enabled=True,size=dict(control='penTilt'),tiltScale=scale,brushProjection=projection)
        for base in ({},dict(roundness=.43,angle=37),dict(tip=tip),dict(tip=tip,angle=-21,roundness=.72)):
            brush = dict(base,shapeDynamics=shape)
            for pts in ([[31.25,25.75,1,61,-32,70]],pen):
                for hardness in (0,.52,1):
                    yield ['alpha'],[dict(stroke,points=pts,hardness=hardness,brush=brush)],1
                yield ['alpha'],[select,dict(soft,erase=True,points=pts,brush=dict(brush,pressureSize=True,wetEdges=True))],1
    for size in (1,2.5,10,31):
        for x,y in ((0,0),(0,45),(-75,0),(63,65)):
            pts = [[22.25,19.75,.62,x,y,112],[58.25,36.25,1,x,y,112]]
            for base in ({},dict(roundness=.35,angle=67),dict(tip=bitmap(18,10,True))):
                for projection in (False,True):
                    shape = dict(enabled=True,size=dict(control='penTilt'),tiltScale=2,brushProjection=projection)
                    brush = dict(base,shapeDynamics=shape)
                    yield ['alpha'],[dict(stroke,size=size,points=pts,hardness=1,brush=brush,smoothing=False)],1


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
