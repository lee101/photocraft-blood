"""Check hidden samples and signed layer bounds after Block Eraser strokes."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_split
from check_fx import oracle
from check_press_extent import FRAMES


def cases():
    for colors in (3,4):
        for i, (x,y,w,h) in enumerate(FRAMES):
            for zoom in (.3333,.6667,1,2.75,23):
                tap = dict(op='paint.pencil',block=True,erase=True,zoom=zoom,
                           points=[[x+w/2,y+h/2]],seed=17)
                drag = dict(tap,points=[[-9.5,-8],[4,5],[72.9,49.8],[88,61]])
                for stack in (0,1):
                    for steps in ([tap],[drag],[dict(drag,erase=False,color='#ab5823'),tap]):
                        yield [f'b{colors}_{i}_{stack}'],steps,1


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
