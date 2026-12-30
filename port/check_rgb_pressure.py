"""Pressure transfer, diameter, pitch and smoothing on RGB layers."""
from pathlib import Path
import tempfile

import check_rgb_fill
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    new = dict(op='layer.new.layer',name='Pen')
    for controls in (dict(pressureSize=True),dict(pressureOpacity=True),
                     dict(pressureSize=True,pressureOpacity=True)):
        pen = dict(size=20,hardness=.39,opacity=.76,spacing=.21,flow=.71,**controls)
        stroke = dict(op='paint.stroke',seed=61,brush=pen,color='#889921',
                      points=[dict(x=16,y=7,pressure=.32),[26,33,.8],dict(x=63,y=19)])
        yield ['alpha'],[stroke],1
        yield ['alpha'],[new,select,dict(stroke,size=13,opacity=.5)],1
    for diameter in (0,.12,.4,.93,1.33,1.8,2.1,2.9,3.29,3.31):
        for points in ([[24.25,22.75,diameter/20]],
                       [[6,11,diameter/20],[68,42,diameter/20]]):
            yield ['alpha'],[dict(op='paint.stroke',points=points,size=20,seed=3,
                                 erase=True,smoothing=False,brush=dict(pressureSize=True))],1
    samples = ([[21.5,18.5,.4]], [[6,11,.17],[69,45,.94]],
               [[5,45,.8],[27,12,.31],[42,40,.9],[70,4,.1]],
               [[3,33],[63,18,.02],[71,46,.72]])
    for points in samples:
        for size,opacity in ((False,False),(False,True),(True,False),(True,True)):
            dab = dict(op='paint.stroke',points=points,size=21,color='#176bca',seed=7,
                       brush=dict(pressureSize=size,pressureOpacity=opacity))
            soft = dict(dab,hardness=.33,flow=.65,spacing=.2,opacity=.77)
            for steps in ([dab],[dict(dab,smoothing=False)],[soft],[select,soft],
                          [new,soft],[dict(soft,erase=True)],[dict(dab,mode='multiply')]):
                yield ['alpha'],steps,1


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
