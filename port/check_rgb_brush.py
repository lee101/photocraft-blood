"""Compare seeded RGB8 Brush and Eraser on transparent and locked surfaces."""
from pathlib import Path
import tempfile

from check_fx import oracle
import check_rgb_fill


def cases():
    for method in range(4):
        yield [f'rgb{method}'],[dict(op='paint.stroke',points=[[15,18],[138,66]],
                                      size=26,hardness=.4,erase=True,seed=15)],1
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    new = dict(op='layer.new.layer',name='Glaze')
    for seed,points in enumerate(([[19.5,24.5]], [[7,11],[66,43]],
                                  [[-4,8],[32,39],[45,9],[80,52]])):
        dab = dict(op='paint.stroke',points=points,size=17,color='#176bca',seed=seed)
        for stroke in (dab,dict(dab,hardness=.32,opacity=.61,flow=.75,spacing=.15),
                       dict(dab,size=8,color='#176bca89',smoothing=False)):
            erase = dict(stroke,erase=True)
            for prefix in ([],[select]):
                for name in ('alpha','opaque'):
                    for cmd in (stroke,erase):
                        yield [name],prefix+[cmd],1
                yield ['alpha'],[new,*prefix,stroke],1
                yield ['alpha'],[new,*prefix,stroke,dict(erase,size=5)],1
    modes = dict.fromkeys(steps[-1]['mode'] for _,steps,_ in check_rgb_fill.cases())
    for mode in modes:
        stroke = dict(op='paint.stroke',points=[[1,2],[32,39],[71,11]],size=19,
                      hardness=.33,opacity=.73,flow=.65,seed=712,color='#c95126',mode=mode)
        yield ['alpha'],[stroke],1
        yield ['alpha'],[select,dict(stroke,color='#c95126aa',target='pixels')],1
        if mode not in ('behind','clear'):
            yield ['opaque'],[stroke],1


def fixture(folder):
    check_rgb_fill.fixture(folder,cases)


def compare(folder):
    check_rgb_fill.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
