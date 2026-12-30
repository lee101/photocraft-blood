"""Compare editable RGB and CMYK Color Balance layers with PhotoCraft."""
from pathlib import Path
from struct import pack
import tempfile

import check_press_adjust
from check_fx import oracle
from check_mixer import ALL,inputs as stack_inputs


def tags(colors):
    for preserve in (False,True):
        yield b'blnc'+pack('>9hBx',-27,31,16,78,-61,35,14,-22,31,preserve)


def inputs(folder):
    stack_inputs(folder,tags)


def cases():
    for colors in (3,4):
        for i in range(len(ALL)):
            for j,_ in enumerate(tags(colors)):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
    new = dict(op='layer.newAdjustmentLayer.colorBalance')
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    a = dict(new,shadows=[-23,37,-12],midtones=[75,-42,3],highlights=[41,17,-57])
    cut = dict(new,shadows=[-100,100,12],highlights=[100,-100,0])
    for name in ('single3','stack3','opaque3','folder3','single4','stack4','opaque4','folder4','normal4'):
        for steps in ([new],[a],[cut],[select,a],[a,dict(edit,preserveLuminosity=False)],
                      [a,dict(edit,midtones=[120,-34.5,4.5])],[a,dict(edit,shadows=[18,31,-17])],
                      [a,dict(edit,highlights=[-12,33,-11])],[dict(a,opacity=.413,mode='multiply')],
                      [a,dict(op='layer.layerMask.delete')],[a,dict(op='layer.hideLayers')],
                      [a,dict(op='layer.newAdjustmentLayer.invert')],[a,a],
                      [a,dict(op='layer.layerMask.edit',density=63,feather=2)]):
            yield [name],steps,1
    for j in range(2):
        yield [f'plain{j}'],[],1


def fixture(folder):
    check_press_adjust.fixture(folder,inputs,cases)


def compare(folder):
    check_press_adjust.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
