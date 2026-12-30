"""Timed mouse and pen smoothing, catch-up, pulled strings and speed spacing."""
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
    for pts in (mouse,pen,held,fast):
        for amount in (0,.01,.04,.1,.25,.39,.5,1):
            for catch,end in ((True,False),(True,True),(False,False)):
                sm = dict(amount=amount,catchUp=catch,catchUpOnEnd=end)
                brush = dict(smoothing=sm)
                yield ['alpha'],[dict(stroke,points=pts,brush=brush)],1
                rich = dict(brush,pressureSize=True,pressureOpacity=True,roundness=.6,
                            shapeDynamics=dict(enabled=True,angle=dict(control='rotation')))
                yield ['alpha'],[new,dict(soft,points=pts,brush=rich)],1
    for zoom in (.5,1,3):
        for adjust in (False,True):
            for amount in (.05,.17,.7):
                sm = dict(amount=amount,pulledString=True,adjustForZoom=adjust,catchUpOnEnd=True)
                for pts in (mouse,pen,stroke['points']):
                    brush = dict(smoothing=sm,pressureSize=True,dualBrush=dict(enabled=True,size=13))
                    yield ['alpha'],[select,dict(soft,zoom=zoom,points=pts,brush=brush,erase=True)],1
    for pts in (mouse,pen,fast,held,stroke['points']):
        for smooth in (False,0,.16,.71):
            for brush in (dict(angle=42,roundness=.4),dict(pressureSize=True,wetEdges=True),
                          dict(tip=bitmap(12,7,False),scattering=dict(enabled=True,count=2,scatter=dict(jitter=.7)))):
                brush['spacingEnabled'] = False
                yield ['opaque'],[dict(soft,points=pts,brush=brush,smoothing=smooth)],1
    for times in ([0,0,8,8,34],[12,28,43,44,60],[0,17,67,126,22000],[1,51,51,56,60]):
        for pen_flag in (0,1):
            points = [p[:6]+[t,.5,pen_flag] for p,t in zip(pen,times)]
            for sm in (dict(catchUp=False),dict(amount=.19,catchUpOnEnd=True),
                       dict(enabled=False,amount=.31),dict(pulledString=True)):
                for speed in (False,True):
                    brush = dict(smoothing=sm,spacingEnabled=not speed,pressureSize=True)
                    yield ['alpha'],[dict(soft,brush=brush,points=points)],1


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
