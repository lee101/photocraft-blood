"""Block Eraser screen-pixel geometry and the endpoint of short strokes."""
from pathlib import Path
import tempfile

import check_rgb_fill
from check_fx import oracle


def cases():
    dot = dict(op='paint.pencil',block=True,erase=True,points=[[33,24]],seed=17)
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    for zoom in (.125,.25,1/3,.3333,.5,2/3,.8,1,1.5,2,3,4,7,12,16,22,32,64,128,256):
        tap = dict(dot,zoom=zoom)
        drag = dict(tap,points=[[11.2,9.7],[25.3,36.7],[61.17,21.4]])
        for steps in ([tap],[dict(tap,points=[[33.5,24.5]])],
                      [dict(tap,points=[[33.3,24.8]],displayScale=2)],
                      [dict(tap,points=[[1.7,.9],[2,1.1]])],
                      [drag],[select,drag],
                      [dict(drag,opacity=.1,size=23,hardness=.2,flow=.3,
                            brush=dict(pressureSize=True,noise=True))],
                      [dict(drag,erase=False,color='#da871a')]):
            yield ['alpha'],steps,1


def fixture(folder):
    check_rgb_fill.fixture(folder,cases)


def compare(folder):
    check_rgb_fill.compare(folder,cases,implicit_opaque=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
