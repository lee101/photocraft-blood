"""Magic Eraser on signed layer frames, partial selection and repeated clicks."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_split
from check_fx import oracle
from check_press_extent import FRAMES


def cases():
    box = dict(op='select.rect',x=13,y=9,width=17,height=23)
    outside = dict(op='paint.magicEraser',x=6,y=3,tolerance=255)
    for i in range(len(FRAMES)):
        for stack in range(2):
            for tol in (8,65,255):
                dot = dict(op='paint.magicEraser',x=21.9,y=14.2,tolerance=tol)
                for steps in ([dot],[dot,dot],[dict(dot,contiguous=False)],
                              [dict(dot,opacity=50)],[dict(dot,sampleAllLayers=True)],
                              [box,dot],[box,outside],[box,dict(outside,contiguous=False)],
                              [box,dict(outside,sampleAllLayers=True)],
                              [dict(box,ellipse=True,antiAlias=True),dot],
                              [dict(dot,target=dict(color=1))],[dict(dot,target=dict(colors=[0,2]))]):
                    yield [f'b3_{i}_{stack}'],steps,1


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
