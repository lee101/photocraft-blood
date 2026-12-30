"""Editable Brightness/Contrast: legacy brit and modern brit/CgEd pairs."""
from pathlib import Path
from struct import pack
import tempfile

import check_press_adjust
from check_fx import oracle
from check_mixer import ALL,inputs as stack_inputs
from check_press_layers import psd


def blocks(b,c,legacy):
    old = b'brit'+pack('>hhhB',b,c,127,0)
    if legacy is None:
        return (old,)
    desc = b'CgEd'+pack('>III4sI',16,0,0,b'null',4)
    for name,value in ((b'Vrsn',1),(b'Brgh',b),(b'Cntr',c)):
        desc += pack('>I4s4si',0,name,b'long',value)
    desc += pack('>I',9)+b'useLegacybool'+bytes([legacy])
    return old,desc


def tags(colors):
    yield blocks(40,30,None)
    yield blocks(-76,49,False)
    yield blocks(122,-31,False)
    yield blocks(-12,100,True)


def inputs(folder):
    stack_inputs(folder,tags)
    for colors in (3,4):
        for i,tag in enumerate([blocks(42,-100,True),blocks(0,99,None),
                                blocks(0,100,None),blocks(25,30,False)[::-1]]):
            data = psd([(b'norm',255,True,True),(b'norm',255,False,True)],
                       adjustments={1:tag},colors=colors)
            (folder/f'edge{colors}_{i}.psd').write_bytes(data)


def cases():
    for colors in (3,4):
        for i in range(len(ALL)):
            for j,_ in enumerate(tags(colors)):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
    new = dict(op='layer.newAdjustmentLayer.brightnessContrast')
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    a = dict(new,brightness=45,contrast=-23)
    b = dict(new,brightness=-60,contrast=75,legacy=True)
    for name in ('single3','stack3','opaque3','folder3','single4','stack4','opaque4','folder4','normal4'):
        for steps in ([new],[a],[b],[select,a],[a,b],[a,dict(edit,contrast=50)],
                      [b,dict(edit,legacy=False)],[a,dict(edit,brightness=127)],
                      [dict(b,contrast=100)],[dict(a,opacity=.413,mode='multiply')],
                      [dict(a,brightness=39.5,contrast=-32.25)],
                      [a,dict(op='layer.layerMask.edit',density=63,feather=2)]):
            yield [name],steps,1
    for colors in (3,4):
        for j in range(4):
            yield [f'edge{colors}_{j}'],[],1
            yield [f'm{colors}_0_{j}_0'],[dict(edit,brightness=16)],1


def fixture(folder):
    def rounded(i,steps):
        return any(isinstance(s.get('brightness'),float) for s in steps)
    check_press_adjust.fixture(folder,inputs,cases,rounded)


def compare(folder):
    check_press_adjust.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
