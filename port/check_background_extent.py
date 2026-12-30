"""Background Eraser: signed layer edges, shift-click, pressure and brush geometry."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_split
from check_fx import oracle
from check_press_extent import FRAMES


def cases():
    for mode in (3,4):
        for i,(x,y,w,h) in enumerate(FRAMES):
            for stack in range(2):
                dot = dict(op='paint.backgroundEraser',size=19,hardness=.6,seed=41,
                           points=[[x+w/2,y+h/2]],tolerance=92)
                drag = dict(dot,points=[[-11,-5,.4],[19,19,.7],[63,36,.6],[80,54,.9]])
                for steps in ([dot],[drag],[dict(drag,limits='findEdges')],
                              [dict(drag,limits='discontiguous')],[dict(drag,sampling='once')],
                              [dict(drag,brush=dict(pressureSize=True))],
                              [dict(drag,flow=.49,opacity=.3,spacing=.21)],
                              [dict(drag,brush=dict(angle=30,roundness=.49))],
                              [dict(drag,smoothing=1,mouseShiftClick=True,spacing=.6)],
                              [dict(dot,brush=dict(pressureSize=True),points=[[30,20,.01]])]):
                    yield [f'b{mode}_{i}_{stack}'],steps,1


def fixture(folder):
    check_brush_extent.inputs(folder)
    check_split.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
