"""Scattering, count control and per-dab streams on RGB layers."""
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
    for both in (False,True):
        for count in (1,3,16):
            for control in ('off','penPressure','fade'):
                spread = dict(control=control,jitter=2.5,fadeSteps=14,curve=curve)
                sc = dict(enabled=True,bothAxes=both,scatter=spread,count=count)
                axis = dict(control=control,jitter=.43,minimum=.16,fadeSteps=11,curve=curve)
                brush = dict(scattering=sc)
                varied = dict(scattering=dict(sc,countJitter=axis),
                              shapeDynamics=dict(enabled=True,size=axis),
                              transfer=dict(enabled=True,opacity=axis,flow=axis))
                for path in ([[34.25,23.5,.78]],[[65,42,.93],[4,5,.12]],stroke['points']):
                    yield ['alpha'],[dict(stroke,brush=brush,points=path)],1
                    yield ['alpha'],[dict(soft,brush=varied,points=path)],1
                    yield ['alpha'],[dict(stroke,erase=True,brush=varied,points=path,smoothing=False)],1
                texture = dict(enabled=True,eachTip=True,depthJitter=axis,
                               pattern=dict(procedural=dict(style='canvas',seed=74,size=32)))
                yield ['alpha'],[new,select,dict(soft,brush=dict(varied,texture=texture,noise=True))],1
                yield ['alpha'],[dict(soft,brush=dict(varied,pressureSize=True,pressureOpacity=True))],1
    for count,spread in ((0,0),(17,0),(3,10),(4,1.75)):
        sc = dict(enabled=True,count=count,scatter=dict(jitter=spread))
        for seed in (0,375):
            for both in (False,True):
                brush = dict(scattering=dict(sc,bothAxes=both))
                yield ['alpha'],[dict(soft,brush=brush,seed=seed,size=13)],1
                yield ['alpha'],[dict(stroke,brush=dict(brush,pressureSize=True),seed=seed,
                                      erase=True,smoothing=False,points=[[26,23,.043]])],1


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
