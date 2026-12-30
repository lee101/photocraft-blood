"""Check Magic Eraser in native Lab and CMYK, including color components."""
from pathlib import Path
import tempfile

import check_cmyk
import check_brush_extent
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    for mode in ('lab','press'):
        targets = [None,dict(color=1),dict(colors=[0,2])]
        for target in targets:
            for tol in (0,16,32,121,255):
                cmd = dict(op='paint.magicEraser',x=33.5,y=24,tolerance=tol)
                if target:
                    cmd['target'] = target
                for steps in ([cmd],[select,cmd],[dict(cmd,opacity=43)],
                              [dict(cmd,antiAlias=False)],[dict(cmd,contiguous=False)],
                              [dict(cmd,sampleAllLayers=True)]):
                    yield [mode+'2'],steps,1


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
