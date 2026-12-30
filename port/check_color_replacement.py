"""Color Replacement: four blend modes, selection, sampling and pressure."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_magic_eraser
import check_split
from check_fx import oracle


def cases():
    box = dict(op='select.rect',x=15,y=9,width=30,height=23,ellipse=True,antiAlias=True)
    for name in ('opaque','strip','alpha','stack'):
        default = dict(op='paint.colorReplacement',points=[[24,22]])
        yield [name],[default],1
        yield [name],[dict(default,color=[.27,.85,.53],tolerance=120)],1
        for mode in ('hue','saturation','color','luminosity'):
            for limits in ('discontiguous','contiguous','findEdges'):
                dot = dict(op='paint.colorReplacement',size=19,hardness=.75,seed=173,
                           points=[[24.3,22.8]],mode=mode,limits=limits,color='#358ec1')
                drag = dict(dot,points=[[13.2,9.4,.4],[24.3,22.8,.7],[58.1,33.2,1.]])
                for steps in ([dot],[dict(dot,tolerance=0)],[dict(dot,tolerance=100)],
                              [dict(dot,antiAlias=False)],[dict(dot,opacity=.43)],
                              [box,dot],[drag],[box,drag],[dict(drag,toleranceControl='penPressure')],
                              [dict(drag,sampling='once')],[dict(drag,tolerance=90)],
                              [dict(drag,sampling='backgroundSwatch',tolerance=98)]):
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
