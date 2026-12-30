"""Magic Eraser on native Lab alpha, backgrounds and out-of-gamut colors."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_split
from check_fx import oracle
from check_press_layers import psd


def cases():
    rect = dict(op='select.rect',x=7,y=8,width=41,height=26)
    for name in ('opaque','alpha'):
        for tol in (0,1,32,67,128,177,254,255):
            c = dict(op='paint.magicEraser',x=23.9,y=14.2,tolerance=tol)
            twice = dict(c,opacity=52)
            for steps in ([c],[twice,c],[c,dict(c,x=22.8,y=16.2)],
                          [dict(c,contiguous=False)],[twice],
                          [dict(c,sampleAllLayers=True)],[rect,c],
                          [dict(rect,ellipse=True,antiAlias=True),c],
                          [dict(c,target=dict(color=1))],[dict(c,target=dict(colors=[0,2]))]):
                yield [name],steps,1


def fixture(folder):
    (folder/'render-layers').touch()
    for name in ('opaque','alpha'):
        data = psd([(b'norm',255,name=='alpha',True)],colors=3)
        (folder/f'{name}.psd').write_bytes(data[:24]+bytes([0,9])+data[26:])
    check_split.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
