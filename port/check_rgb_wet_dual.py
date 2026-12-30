"""Wet Edges and independent Dual Brush masks on RGB layers."""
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
    wet = dict(wetEdges=True)
    color = dict(enabled=True,hueJitter=.7,brightnessJitter=.2)
    for points in ([[26.25,25.75]],[[7,22],[69,22]],stroke['points']):
        for hardness in (0,.39,1):
            for size in (1,4,10,30,60):
                dab = dict(stroke,points=points,hardness=hardness,size=size,brush=wet)
                yield ['alpha'],[dab],1
                yield ['alpha'],[dict(dab,smoothing=False)],1
                yield ['alpha'],[new,select,dict(dab,smoothing=0)],1
        for settings in (dict(pressureSize=True),dict(pressureOpacity=True),
                         dict(noise=True),dict(colorDynamics=color)):
            pen = dict(soft,points=points,brush=dict(wet,**settings))
            yield ['alpha'],[pen],1
            yield ['alpha'],[dict(pen,erase=True)],1
    for mode in ('multiply','subtract','darken','overlay','colorDodge','colorBurn',
                 'linearBurn','hardMix','linearHeight','height'):
        for both,flip,count in ((False,False,1),(False,True,2),(True,False,3)):
            dual = dict(enabled=True,mode=mode,size=10,hardness=.21,spacing=.38,
                        scatter=1.17,bothAxes=both,count=count,flip=flip)
            brush = dict(dualBrush=dual)
            yield ['alpha'],[dict(stroke,brush=brush)],1
            yield ['alpha'],[new,dict(soft,brush=brush)],1
            yield ['alpha'],[select,dict(soft,brush=dict(brush,wetEdges=True),erase=True)],1
            rich = dict(brush,wetEdges=True,colorDynamics=color,pressureSize=True,pressureOpacity=True,
                        texture=dict(enabled=True,depth=.57,eachTip=both))
            yield ['alpha'],[dict(soft,brush=rich,mode='multiply')],1
    for ratio in (.1,.43,.84):
        for angle in (0,32,-74):
            for hardness in (0,.37,1):
                dual = dict(enabled=True,size=23,roundness=ratio,angle=angle,hardness=hardness,
                            scatter=.83,count=2,spacing=.31)
                for mode in ('multiply','hardMix','linearHeight'):
                    brush = dict(dualBrush=dict(dual,mode=mode),wetEdges=True)
                    yield ['alpha'],[dict(soft,brush=brush)],1
    for size in (1,2.3,5,11,31):
        dual = dict(enabled=True,size=size,spacing=.64)
        for base in (dict(dualBrush=dual),dict(size=16,dualBrush=dual),dict(dualBrush=dict(enabled=True))):
            yield ['alpha'],[dict(soft,size=13,brush=base)],1
            yield ['alpha'],[dict(stroke,brush=base,points=[[12.75,21.5]])],1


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
