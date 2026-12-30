"""Compare Block Eraser on native color planes and individual components."""
from pathlib import Path
import tempfile

import check_cmyk
import check_lab
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    drag = dict(op='paint.pencil',block=True,erase=True,seed=17,
                points=[[8.3,9.7,.3],[25.3,36.7,.8],[61.17,21.4,.2]])
    for mode in ('rgb','g','lab','press'):
        targets = [None] if mode == 'g' else [None,dict(color=1),dict(colors=[0,2])]
        for target in targets:
            for zoom in (.3333,2/3,1,3,16,32,128):
                cmd = dict(drag,zoom=zoom)
                if target:
                    cmd['target'] = target
                for steps in ([cmd],[select,cmd],[dict(cmd,erase=False,color='#348acd')]):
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
