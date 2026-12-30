"""Airbrush click, timed deposition, held catch-up and Eraser build-up."""
from pathlib import Path
import tempfile

import check_cmyk
import check_lab
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    stroke = dict(op='paint.stroke',size=19,spacing=.24,seed=37,color='#348acd',
                  points=[[8,12,.19,23,51,20,0],[23,39,.72,-42,18,54,17],[45,8,.95,68,1,180,152],[69,34,.25,21,-58,49,176]])
    soft = dict(stroke,hardness=.39,opacity=.73,flow=.61)
    dual = dict(enabled=True,size=12,hardness=.51,spacing=.57,roundness=.45,angle=33,
                scatter=.68,bothAxes=True,count=2,mode='multiply')
    base = dict(buildUp=True,buildUpRate=38,smoothing=dict(amount=.19,catchUpOnEnd=True),angle=52,roundness=.44,shapeDynamics=dict(enabled=True,brushProjection=True))
    shape = dict(enabled=True,size=dict(control='penTilt'),tiltScale=1.23,angle=dict(control='rotation',jitter=.51),
                 roundness=dict(control='penTilt',minimum=.2,jitter=.35))
    for mode in ('rgb','g','lab','press'):
        targets = [None] if mode=='g' else [None,dict(color=1),dict(colors=[0,2])]
        for target in targets:
            for brush in (base,dict(base,dualBrush=dual),
                          dict(base,shapeDynamics=shape,dualBrush=dual,wetEdges=True,pressureSize=True,noise=True),
                          dict(base,shapeDynamics=shape,dualBrush=dual,wetEdges=True,colorDynamics=dict(enabled=True,hueJitter=.65))):
                cmd = dict(soft,brush=brush)
                if target:
                    cmd['target'] = target
                yield [mode+'0'],[cmd],1
                yield [mode+'2'],[select,dict(cmd,hardness=1,flow=1,opacity=1,smoothing=.43)],1


def fixture(folder):
    check_cmyk.fixture(folder,cases)


def compare(folder):
    check_lab.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
