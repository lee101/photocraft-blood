"""Color Dynamics across native process planes and channel targets."""
from pathlib import Path
import tempfile

import check_cmyk
import check_lab
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    stroke = dict(op='paint.stroke',size=19,spacing=.24,seed=37,color='#348acd',
                  points=[[8,12,.19],[23,39,.72],[45,8,.95],[69,34,.25]])
    soft = dict(stroke,hardness=.39,opacity=.73,flow=.61)
    curve = [[0,0],[.1,.39],[.23,.43],[.85,.46],[1,1]]
    rich = dict(enabled=True,hueJitter=.61,saturationJitter=.72,brightnessJitter=.51,purity=.17,
                fgBg=dict(jitter=.55,control='penPressure',curve=curve))
    for mode in ('rgb','g','lab','press'):
        targets = [None] if mode=='g' else [None,dict(color=1),dict(colors=[0,2])]
        for target in targets:
            for per in (False,True):
                for settings in (rich,dict(enabled=True,hueJitter=.42,purity=-.34)):
                    brush = dict(colorDynamics=dict(settings,perTip=per))
                    cmd = dict(soft,brush=brush)
                    if target:
                        cmd['target'] = target
                    yield [mode+'0'],[cmd],1
                    yield [mode+'2'],[select,dict(cmd,hardness=1,flow=1)],1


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
