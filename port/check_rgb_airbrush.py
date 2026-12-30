"""Airbrush click, timed deposition, held catch-up and Eraser build-up."""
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
    coords = [(5,11),(18,34),(35,7),(46,41),(69,11)]
    pen = [[x,y,.15+.2*i,i*12,30,350+i*6,i*8] for i,(x,y) in enumerate(coords)]
    mouse = [dict(x=x,y=y,time=i*12) for i,(x,y) in enumerate(coords)]
    held = pen[:3]+[pen[2][:6]+[273]]+[p[:6]+[p[6]+261] for p in pen[3:]]
    fast = [p[:6]+[t,1,0] for p,t in zip(pen,[0,4,8,16,19])]
    tap = [[31.25,22.75]]
    parked = [[31.25,22.75,.15,0,0,0,0],[31.25,22.75,.9,0,0,0,393]]
    for points in (tap,parked,stroke['points']):
        for size in (1,3,7,18,32):
            for hardness in (0,.43,1):
                for rate in (None,24):
                    b = dict(buildUp=True)
                    if rate:
                        b['buildUpRate'] = rate
                    cmd = dict(soft,points=points,size=size,hardness=hardness,flow=.19,brush=b)
                    yield ['alpha'],[new,cmd],1
                    yield ['alpha'],[select,dict(cmd,erase=True)],1
    fade = dict(control='fade',fadeSteps=11,minimum=.2,jitter=.3)
    for pts in (pen,mouse,held,fast,parked):
        for smooth in (False,0,.16):
            for base in ({},dict(pressureOpacity=True,pressureSize=True),dict(wetEdges=True),
                         dict(shapeDynamics=dict(enabled=True,size=fade,angle=fade),angle=23,roundness=.6),
                         dict(transfer=dict(enabled=True,flow=fade,opacity=fade)),
                         dict(spacingEnabled=False,tip=bitmap(10,7,False)),
                         dict(dualBrush=dict(enabled=True,size=13,scatter=.5)),
                         dict(scattering=dict(enabled=True,count=3,countJitter=fade,scatter=fade)),
                         dict(colorDynamics=dict(enabled=True,fgBg=fade,perTip=True,hueJitter=.5))):
                brush = dict(base,buildUp=True,buildUpRate=67)
                yield ['alpha'],[dict(soft,points=pts,brush=brush,smoothing=smooth)],1
    for time in (99,100,101,600,51201):
        pts = [[11,14,.23,0,0,0,0],[58,32,.83,0,0,0,time]]
        for sm in (dict(enabled=False),dict(amount=.15,pulledString=True),dict(amount=.3,catchUp=False)):
            b = dict(buildUp=True,buildUpRate=10,smoothing=sm)
            yield ['alpha'],[dict(soft,points=pts,flow=.09,brush=b)],1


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
