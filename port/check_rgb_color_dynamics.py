"""Seeded Color Dynamics and overlapping dabs on RGB layers."""
from pathlib import Path
import tempfile

import check_rgb_fill
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    new = dict(op='layer.new.layer',name='Pen')
    stroke = dict(op='paint.stroke',size=19,spacing=.24,seed=37,color='#348acd',
                  points=[[8,12,.19],[23,39,.72],[45,8,.95],[69,34,.25]])
    soft = dict(stroke,hardness=.39,opacity=.73,flow=.61)
    curve = [[0,0],[.1,.39],[.23,.43],[.85,.46],[1,1]]
    rich = dict(enabled=True,hueJitter=.61,saturationJitter=.72,brightnessJitter=.51,purity=.17,
                fgBg=dict(jitter=.55,control='penPressure',curve=curve))
    for per in (False,True):
        for settings in (dict(hueJitter=1),dict(saturationJitter=.85),dict(brightnessJitter=.64),
                         dict(purity=-.61),dict(purity=.72),dict(fgBg=dict(jitter=.78)),
                         dict(fgBg=dict(control='fade',fadeSteps=12)),dict(fgBg=dict(control='penPressure')),
                         rich):
            cd = dict(settings,enabled=True,perTip=per)
            brush = dict(colorDynamics=cd)
            for col in ('#348acd','#ffffff','#c9135e81','#000000'):
                yield ['alpha'],[dict(soft,brush=brush,color=col)],1
            yield ['alpha'],[new,dict(stroke,brush=brush)],1
            yield ['alpha'],[select,dict(soft,brush=brush,seed=729)],1
        for control in ('fade','penPressure'):
            axis = dict(jitter=.41,control=control,curve=curve,minimum=.14,fadeSteps=11)
            cd = dict(rich,perTip=per,fgBg=axis)
            brush = dict(colorDynamics=cd,transfer=dict(enabled=True,opacity=axis,flow=axis),
                         shapeDynamics=dict(enabled=True,size=axis))
            for both in (True,False):
                sc = dict(enabled=True,count=4,bothAxes=both,scatter=dict(jitter=1.85),countJitter=axis)
                for each in (True,False):
                    texture = dict(enabled=True,eachTip=each,depthJitter=axis,depth=.64)
                    pen = dict(brush,texture=texture,scattering=sc,noise=True)
                    yield ['alpha'],[dict(stroke,brush=pen)],1
                    yield ['alpha'],[new,select,dict(soft,brush=pen)],1
                    yield ['alpha'],[dict(soft,brush=dict(pen,pressureSize=True,pressureOpacity=True))],1
    modes = dict.fromkeys(steps[-1]['mode'] for _,steps,_ in check_rgb_fill.cases())
    for mode in modes:
        dab = dict(soft,mode=mode,brush=dict(colorDynamics=rich))
        yield ['alpha'],[dab],1
        yield ['alpha'],[select,dict(dab,color='#c95126aa')],1
        if mode not in ('behind','clear'):
            yield ['opaque'],[dab],1
    for seed in (1,798):
        for opacity in (0,.5,1):
            points = [[8,12,1],[70,29,opacity],[8,12,.13]]
            brush = dict(colorDynamics=rich,pressureOpacity=True)
            yield ['alpha'],[dict(stroke,brush=brush,points=points,seed=seed,smoothing=False)],1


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
