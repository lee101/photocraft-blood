"""Gray8 Magic Eraser: damage, native PSD planes, empty layers and alpha."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_split
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    for method in range(4):
        for tol in (0,16,32,121,255):
            cmd = dict(op='paint.magicEraser',x=33.5,y=24,tolerance=tol)
            for steps in ([cmd],[select,cmd],[dict(cmd,opacity=43)],
                          [dict(cmd,antiAlias=False)],[dict(cmd,contiguous=False)],
                          [dict(cmd,sampleAllLayers=True)],[cmd,dict(cmd,x=42,y=37)]):
                yield [f'g{method}'],steps,1


def fixture(folder):
    check_split.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
