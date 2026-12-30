"""Background Eraser: channel limits and straight samples on native planes."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_cmyk
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=10,y=12,width=56,height=39,ellipse=True,antiAlias=True)
    for name in ('g2','lab2','press2'):
        for limits in ('discontiguous','contiguous','findEdges'):
            for sampling in ('continuous','once','backgroundSwatch'):
                dot = dict(op='paint.backgroundEraser',points=[[30,27]],seed=411,
                           size=17,hardness=.4,limits=limits,sampling=sampling,tolerance=81)
                drag = dict(dot,points=[[12,14],[48,35],[78,56]])
                for steps in ([dot],[drag],[select,drag],[dot,drag],
                              [dict(drag,protectForegroundColor=True)]):
                    yield [name],steps,1
                if name != 'g2':
                    for target in (dict(color=1),dict(colors=[0,2])):
                        yield [name],[dict(drag,target=target)],1


def fixture(folder):
    check_cmyk.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
