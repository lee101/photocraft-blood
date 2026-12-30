"""Compare PhotoCraft's tone buildup, selection mixback and channel limits."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_cmyk
import check_magic_eraser
from check_fx import oracle


def cases():
    box = dict(op='select.rect',x=15,y=9,width=30,height=23,ellipse=True,antiAlias=True)
    for name in ('opaque','strip','alpha','stack','g2','lab2','press2'):
        for op in ('paint.dodge','paint.burn'):
            yield [name],[dict(op=op,points=[[25,22]])],1
            for band in ('shadows','midtones','highlights'):
                dot = dict(op=op,range=band,size=19,hardness=75,seed=173,points=[[24.3,22.8]])
                drag = dict(dot,points=[[13.2,9.4,.4],[24.3,22.8,.7],[58.1,33.2,1.]])
                for target in ([dict(color=0)] if name == 'g2' else [dict(color=1),dict(colors=[0,2])]):
                    yield [name],[dict(drag,target=target)],1
                for protect in (True,False):
                    a = dict(dot,protectTones=protect)
                    b = dict(drag,protectTones=protect)
                    for steps in ([a],[dict(a,exposure=100)],[dict(a,exposure=17)],
                                  [b],[box,b],[dict(b,opacity=43,flow=35)],
                                  [dict(b,exposure=78,spacing=25)],[a,b]):
                        yield [name],steps,1
                if name == 'opaque':
                    for e in (25,50,100):
                        yield [name],[dict(drag,altSwap=True,protectTones=False,exposure=e)],1
                if name in ('alpha','lab2','g2','press2'):
                    for opts in (dict(spacing=1,flow=12,exposure=37),
                                 dict(spacing=0,flow=0,exposure=0,opacity=0),
                                 dict(smoothing=False,flow=67,exposure=100),
                                 dict(smoothing=60,flow=21,exposure=47,protectTones=False)):
                        yield [name],[dict(drag,**opts)],1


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
