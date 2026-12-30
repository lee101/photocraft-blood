"""Sequential Sponge edits: native samples, spacing, opacity and selection."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_cmyk
import check_magic_eraser
import check_split
from check_fx import oracle


def cases():
    box = dict(op='select.rect',x=15,y=9,width=30,height=23,ellipse=True,antiAlias=True)
    for name in ('opaque','strip','alpha','stack','g2','lab2','press2'):
        yield [name],[dict(op='paint.sponge',points=[[25,22]])],1
        for target in ([dict(color=0)] if name == 'g2' else [dict(color=1),dict(colors=[0,2])]):
            yield [name],[dict(op='paint.sponge',points=[[25,22]],flow=50,target=target)],1
        for mode in ('desaturate','saturate'):
            for vibrance in (True,False):
                dot = dict(op='paint.sponge',size=19,hardness=75,seed=173,
                           points=[[24.3,22.8]],mode=mode,vibrance=vibrance,flow=50)
                drag = dict(dot,points=[[13.2,9.4,.4],[24.3,22.8,.7],[58.1,33.2,1.]])
                for steps in ([dot],[dict(dot,flow=100)],[dict(dot,flow=35)],
                              [dict(dot,spacing=25)],[dict(dot,opacity=43)],
                              [box,dot],[drag],[box,drag],[dict(drag,opacity=72)],
                              [dict(drag,spacing=12.5)],[dict(drag,spacing=25)],
                              [dict(drag,spacing=50)],[dict(drag,spacing=100)],
                              [dict(drag,flow=100)],[dict(drag,flow=35)],
                              [dict(drag,hardness=100)],[dot,drag]):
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
