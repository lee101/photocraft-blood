"""Shape size, Transfer, texture dynamics and response curves on RGB layers."""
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
    for control in ('off','penPressure','fade'):
        for jitter in (0,.7):
            for knots in ([],curve):
                axis = dict(control=control,fadeSteps=17,minimum=.21,jitter=jitter,curve=knots)
                shape = dict(enabled=True,size=axis)
                transfer = dict(enabled=True,opacity=axis,flow=axis)
                for brush in (dict(transfer=dict(enabled=True,opacity=axis)),
                              dict(transfer=dict(enabled=True,flow=axis)),
                              dict(shapeDynamics=shape),
                              dict(shapeDynamics=shape,transfer=transfer),
                              dict(shapeDynamics=shape,transfer=transfer,pressureSize=True,pressureOpacity=True)):
                    yield ['alpha'],[dict(soft,brush=brush)],1
                    yield ['alpha'],[dict(stroke,brush=brush,erase=True,smoothing=False)],1
                    yield ['alpha'],[new,select,dict(soft,brush=brush,mode='multiply')],1
    for steps in (1,5,16):
        axis = dict(control='fade',fadeSteps=steps)
        for brush in (dict(shapeDynamics=dict(enabled=True,size=axis)),
                      dict(transfer=dict(enabled=True,flow=axis)),
                      dict(transfer=dict(enabled=True,opacity=axis))):
            yield ['alpha'],[dict(stroke,brush=brush)],1
            yield ['alpha'],[dict(soft,brush=brush,erase=True)],1
    for knots in ([[.9,1],[.6,.1],[.3,.4],[0,.1],[.3,.7]],
                  [[i/21,(i/21)**2] for i in range(22)],[[0,0],[1,1]],curve):
        for control in ('penPressure','fade'):
            axis = dict(control=control,curve=knots,minimum=.04,fadeSteps=24,jitter=.32)
            texture = dict(enabled=True,eachTip=True,depthJitter=axis)
            for brush in (dict(texture=texture),dict(transfer=dict(enabled=True,flow=axis)),
                          dict(shapeDynamics=dict(enabled=True,size=axis))):
                yield ['alpha'],[dict(soft,brush=brush)],1
    for axis in (dict(control='penPressure'),dict(control='penPressure',jitter=.35)):
        brush = dict(shapeDynamics=dict(enabled=True,size=axis))
        for diameter in (.5,1.15,2.3):
            dab = dict(stroke,brush=brush,points=[[17.5,23.75,diameter/19]],smoothing=False,erase=True)
            yield ['alpha'],[dab],1
            yield ['alpha'],[dict(dab,brush=dict(brush,transfer=dict(enabled=True)))],1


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
