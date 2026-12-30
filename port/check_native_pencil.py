"""Pencil on 8-bit native surfaces, components and selections."""
from pathlib import Path
import tempfile

import check_cmyk
import check_lab
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    pen = dict(op='paint.pencil',size=9,seed=37,color='#348acd',
               points=[[8,12,.19],[23,39,.72],[45,8,.95],[69,34,.25]])
    for mode in ('rgb','g','lab','press'):
        targets = [None] if mode == 'g' else [None,dict(color=1),dict(colors=[0,2])]
        for target in targets:
            for size in (1,6,17):
                cmd = dict(pen,size=size)
                if target:
                    cmd['target'] = target
                auto = dict(cmd,autoErase=True)
                for steps in ([auto],[cmd,auto],[dict(auto,autoEraseBackground=True)],[cmd],[select,dict(cmd,opacity=.5)],[dict(cmd,erase=True)],
                              [dict(cmd,brush=dict(pressureSize=True,pressureOpacity=True))],
                              [dict(cmd,hardness=.4,spacing=.37,flow=.62,opacity=.73)]):
                    yield [mode+'2'],steps,1


def fixture(folder):
    check_cmyk.fixture(folder,cases)


def compare(folder):
    check_lab.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
