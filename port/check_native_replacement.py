"""Check Color Replacement in native Lab and CMYK."""
from pathlib import Path
import tempfile

import check_cmyk
import check_brush_extent
from check_fx import oracle


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    for mode in ('lab','press'):
        for blend in ('color','hue','saturation','luminosity'):
            for limits in ('contiguous','discontiguous','findEdges'):
                cmd = dict(op='paint.colorReplacement',points=[[33.5,24]],size=23,
                           mode=blend,color='#ad3a19',limits=limits,seed=19)
                drag = dict(cmd,points=[[12.5,21.5],[64.2,32.8]],tolerance=78)
                for steps in ([cmd],[select,cmd],[dict(cmd,opacity=.43)],
                              [dict(cmd,antiAlias=False)],[drag],[select,drag],
                              [dict(drag,sampling='once')],[dict(drag,sampling='backgroundSwatch')]):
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
