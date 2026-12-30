"""Background Eraser: tip geometry, flow, pressure and spacing."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_magic_eraser
import check_split
from check_fx import oracle


def cases():
    from check_rgb_sampled import bitmap
    tips = [dict(tip=bitmap(6,9,False,True)),dict(aliased=True),dict(wetEdges=True),
            dict(pressureSize=True,pressureOpacity=True),dict(spacingEnabled=False),
            dict(noise=True),dict(roundness=.68,angle=60),dict(flow=.58)]
    for name in ('opaque','strip','alpha'):
        for limits in ('discontiguous','contiguous','findEdges'):
            for brush in tips:
                c = dict(op='paint.backgroundEraser',size=17,seed=75,hardness=.5,tolerance=89,
                         limits=limits,brush=brush,points=[[22.5,22.5]])
                yield [name],[c],1
                yield [name],[dict(c,points=[[6,7,.4],[38,25,.7],[62,22,1.]])],1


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
