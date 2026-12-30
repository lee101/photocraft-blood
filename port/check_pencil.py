"""Pencil grid, spacing, transparency and Auto Erase against engine-paint."""
from pathlib import Path
import tempfile

import check_rgb_fill
from check_fx import oracle
from check_rgb_sampled import bitmap


def cases():
    line = [[6.3,7.1],[18.6,13],[21,34.7],[67.5,47.5]]
    drag = dict(op='paint.pencil', points=line, seed=37, color='#2867a3')
    select = dict(op='select.rect', x=7,y=8,width=53,height=32,ellipse=True,antiAlias=True)
    new = dict(op='layer.new.layer',name='Pencil')
    for src in ('alpha','opaque'):
        for n in (1,2,3,4,5,6,7,8,9,10,11,12,13,15,16,17,19,20,25,32,41,50):
            pen = dict(drag,size=n)
            for steps in ([dict(pen,points=[[25,22]])], [pen],
                          [dict(pen,spacing=.43,opacity=.5)], [select,dict(pen,hardness=.38)],
                          [new,dict(pen,opacity=.73)]):
                yield [src], steps, 1
        for n in (1,4,11,20):
            pen = dict(drag,size=n)
            for mode in ('multiply','linearDodge','screen','overlay','dissolve','clear','behind'):
                if src == 'opaque' and mode in ('clear','behind'):
                    continue
                yield [src],[dict(pen,mode=mode,opacity=.65)],1
            auto = dict(pen,autoErase=True)
            for steps in ([auto],[pen,auto],[dict(auto,autoEraseBackground=True)],
                          [new,auto,auto],[dict(pen,erase=True)], [dict(pen,flow=.45)],
                          [dict(pen,target=dict(color=1))], [dict(pen,target=dict(colors=[0,2]))]):
                yield [src], steps, 1

        for n in (17,30,35,40,45,50,75,100,150,200,300,500):
            for h in (0,.23,.5,.7,1):
                yield [src],[dict(drag,size=n,hardness=h,points=[[n*.4,19]])],1
        for n in (3,12,21):
            pressure = [[8,12,.19],[23,39,.72],[45,8,.95],[69,34,.25]]
            pen = dict(drag,size=n,points=pressure,opacity=.67)
            for brush in (dict(pressureOpacity=True),dict(pressureSize=True),
                          dict(angle=52,roundness=.44),dict(tip=bitmap(24,32,True)),
                          dict(wetEdges=True),dict(colorDynamics=dict(enabled=True,hueJitter=.5))):
                yield [src],[dict(pen,brush=brush)],1
        for mode in ('normal multiply screen overlay hardLight darken lighten difference exclusion '
                     'softLight colorBurn colorDodge linearBurn linearDodge vividLight linearLight '
                     'pinLight hardMix subtract divide darkerColor lighterColor hue saturation color '
                     'luminosity dissolve reflect glow negation xor paintNetColorBurn paintNetColorDodge').split():
            yield [src],[select,dict(drag,size=9,mode=mode,opacity=.45)],1


def fixture(folder):
    check_rgb_fill.fixture(folder,cases)


def compare(folder):
    check_rgb_fill.compare(folder,cases,implicit_opaque=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
