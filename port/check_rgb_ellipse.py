"""Computed ellipses, shape dynamics and sampled tip pose."""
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
    for size in (1,2.7,7,15,33):
        for angle,ratio in ((0,.1),(0,.5),(30,.81),(45,.3),(-62,.52),(90,.08)):
            brush = dict(roundness=ratio,angle=angle)
            for hardness in (0,.42,1):
                cmd = dict(stroke,size=size,hardness=hardness,brush=brush)
                yield ['alpha'],[dict(cmd,points=[[36.25,25.75]])],1
                yield ['alpha'],[new,cmd],1
                yield ['alpha'],[select,dict(cmd,erase=True,brush=dict(brush,pressureSize=True,wetEdges=True))],1
    for ratio in (.05,.48,.9):
        for angle in (-180,-12,0,32,90,124,172):
            brush = dict(roundness=ratio,angle=angle,pressureSize=True)
            cmd = dict(stroke,size=16,brush=brush,smoothing=False,hardness=1,
                       points=[[11.5,8.5,.03],[45.2,34.7,.82],[56.5,9.7,.05]])
            yield ['alpha'],[dict(cmd,erase=True)],1
            yield ['alpha'],[dict(cmd,brush=dict(brush,pressureSize=False,wetEdges=True))],1
    for control in ('off','fade','penPressure','direction','initialDirection'):
        for jitter in (0,.71):
            shape = dict(enabled=True,angle=dict(control=control,fadeSteps=18,jitter=jitter),
                         roundness=dict(control=control if control in ('fade','penPressure') else 'off',
                                        jitter=.75,minimum=.2,fadeSteps=23),
                         flipXJitter=True,flipYJitter=True)
            base = dict(roundness=.61,angle=29,shapeDynamics=shape)
            for brush in (base,dict(base,tip=bitmap(11,6,True)),dict(base,tip=bitmap(6,4,False,True))):
                yield ['alpha'],[dict(stroke,brush=brush)],1
                yield ['alpha'],[dict(soft,brush=dict(brush,pressureSize=True,pressureOpacity=True))],1
                rich = dict(brush,scattering=dict(enabled=True,count=3,scatter=dict(jitter=1.2)),
                            texture=dict(enabled=True,eachTip=True),wetEdges=True)
                yield ['opaque'],[dict(soft,brush=rich,mode='multiply')],1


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
