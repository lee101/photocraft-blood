"""Blur and Sharpen comparison including native channels, selection and alpha."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_cmyk
import check_magic_eraser
from check_fx import oracle


def tools():
    yield dict(op='paint.blur')
    yield dict(op='paint.sharpen',protectDetail=False)
    yield dict(op='paint.sharpen')


def cases(brushes=tools):
    box = dict(op='select.rect',x=15,y=9,width=30,height=23,ellipse=True,antiAlias=True)
    for name in ('opaque','strip','alpha','stack','g2','lab2','press2'):
        for brush in brushes():
            dot = dict(brush,size=17,hardness=65,seed=173,points=[[24.3,22.8]])
            drag = dict(dot,points=[[13.2,9.4,.4],[24.3,22.8,.7],[58.1,33.2,1.]])
            yield [name],[dict(brush,points=[[25,22]])],1
            for target in ([dict(color=0)] if name == 'g2' else [dict(color=1),dict(colors=[0,2])]):
                yield [name],[dict(drag,target=target)],1
            for mode in ('normal','darken','lighten','hue','saturation','color','luminosity'):
                for cmd in (dot,drag):
                    yield [name],[dict(cmd,mode=mode)],1
            for steps in ([dict(dot,strength=100)],[dict(dot,strength=17)],
                          [box,drag],[dict(drag,opacity=43,flow=35)],
                          [dict(drag,strength=78,spacing=25)],[dot,drag],
                          [dict(drag,sampleAllLayers=True)],[dict(dot,sampleAllLayers=True)],
                          [dict(drag,smoothing=False,spacing=50,mode='color')]):
                yield [name],steps,1


def fixture(folder):
    check_magic_eraser.inputs(folder)
    check_cmyk.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
