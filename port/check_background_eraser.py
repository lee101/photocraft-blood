"""Background Eraser: graded removal, decontamination and stroke sampling."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_magic_eraser
import check_split
from check_fx import oracle


def cases():
    box = dict(op='select.rect',x=15,y=9,width=30,height=23,ellipse=True,antiAlias=True)
    for name in ('opaque','strip','alpha','stack'):
        for limits in ('discontiguous','contiguous','findEdges'):
            for sampling in ('continuous','once','backgroundSwatch'):
                dot = dict(op='paint.backgroundEraser',size=19,hardness=.75,seed=173,
                           points=[[24.3,22.8]],sampling=sampling,limits=limits)
                drag = dict(dot,points=[[13.2,9.4,.4],[24.3,22.8,.7],[58.1,33.2,1.]])
                for steps in ([dot],[dict(dot,tolerance=1)],[dict(dot,tolerance=100)],
                              [dict(dot,hardness=1)],[dict(dot,protectForegroundColor=True)],
                              [box,dot],[drag],[box,drag],[dict(drag,toleranceControl='penPressure')],
                              [dict(drag,mouseShiftClick=True)],[dict(drag,tolerance=90)],
                              [dict(drag,brush=dict(spacing=.8))]):
                    yield [name],steps,1


def fixture(folder):
    check_magic_eraser.inputs(folder)
    check_split.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
