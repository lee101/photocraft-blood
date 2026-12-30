"""Sampled primary and secondary tips on RGB layers."""
from pathlib import Path
import tempfile

import check_rgb_fill
from check_fx import oracle


def bitmap(w,h,binary,encoded=False):
    import base64
    import struct
    values = [(i*37+13)%101 for i in range(w*h)]
    data = [int(i>34 or w*h==1) if binary else i/100 for i in values]
    if encoded:
        raw = b''.join(struct.pack('<H', round(v*65535)) for v in data)
        data = base64.b64encode(raw).decode()
    return dict(sampled=dict(width=w,height=h,data=data))


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    new = dict(op='layer.new.layer',name='Pen')
    stroke = dict(op='paint.stroke',size=19,spacing=.24,seed=37,color='#348acd',
                  points=[[8,12,.19],[23,39,.72],[45,8,.95],[69,34,.25]])
    soft = dict(stroke,hardness=.39,opacity=.73,flow=.61)
    for width,height in ((1,1),(2,2),(4,3),(9,6),(14,17),(32,16)):
        for binary in (True,False):
            tip = bitmap(width,height,binary)
            for size in (1,3.4,7.5,14,23,39):
                pen = dict(stroke,size=size,brush=dict(tip=tip))
                yield ['alpha'],[dict(pen,points=[[36.25,25.75]])],1
                yield ['alpha'],[new,pen],1
                yield ['alpha'],[select,dict(soft,size=size,brush=dict(tip=tip,wetEdges=True),erase=True)],1
    for width,height in ((1,11),(12,1),(2,6),(15,15)):
        tip = bitmap(width,height,True,True)
        for size in (1,4.3,13,31):
            pen = dict(stroke,size=size,smoothing=False)
            yield ['alpha'],[dict(pen,brush=dict(tip=tip,wetEdges=True))],1
            yield ['alpha'],[dict(pen,erase=True,hardness=1,brush=dict(tip=tip,pressureSize=True))],1
    for angle,ratio in ((0,.33),(45,1),(-63,.52)):
        for flip in (True,False):
            tip = bitmap(13,8,False,flip)
            primary = dict(tip=tip,angle=angle,roundness=ratio,flipX=flip,flipY=not flip)
            secondary = dict(enabled=True,tip=bitmap(8,5,True),size=11,angle=angle,
                             roundness=ratio,flip=flip,spacing=.5,scatter=.76,count=2)
            for brush in (primary,dict(dualBrush=secondary),dict(primary,dualBrush=secondary)):
                yield ['opaque'],[dict(stroke,brush=brush)],1
                yield ['alpha'],[dict(soft,brush=dict(brush,pressureSize=True,pressureOpacity=True,
                    wetEdges=True,texture=dict(enabled=True,eachTip=True)))],1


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
