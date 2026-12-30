"""Editable Selective Color: range sliders, layer rendering and PSD exchange."""
from pathlib import Path
from struct import pack
import tempfile

import check_press_adjust
from check_fx import oracle
from check_mixer import ALL,inputs as stack_inputs

RANGES = ('reds','yellows','greens','cyans','blues','magentas','whites','neutrals','blacks')
ROWS = [[50,0,-24,50],[-52,60,9,-4],[20,-75,84,14],[62,9,-46,-35],
        [-6,63,70,32],[86,-54,-22,-8],[25,33,-71,3],[-29,0,52,26],[32,16,-30,-21]]


def tags(colors):
    for method in (0,1):
        yield b'selc'+pack('>HH8x',1,method)+b''.join(pack('>4h',*row) for row in ROWS)


def inputs(folder):
    stack_inputs(folder,tags)


def cases():
    for colors in (3,4):
        for i in range(len(ALL)):
            for j,_ in enumerate(tags(colors)):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
    new = dict(op='layer.newAdjustmentLayer.selectiveColor')
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    a = dict(new,**dict(zip(RANGES,ROWS)))
    for name in ('single3','stack3','opaque3','folder3','single4','stack4','opaque4','folder4','normal4'):
        for steps in ([new],[a],[select,a],[a,dict(edit,method='absolute')],
                      [a,dict(edit,blacks=[120,-34.5,4.5,-208])],
                      [a,dict(edit,colors='neutrals',cyan=45,magenta=-18,yellow=0,black=24)],
                      [dict(new,method='absolute',relative=True,colors='blues',black=-60)],
                      [dict(a,opacity=.413,mode='multiply')],[a,dict(op='layer.layerMask.delete')],
                      [a,dict(op='layer.hideLayers')],[a,dict(op='layer.newAdjustmentLayer.invert')],
                      [a,dict(a,relative=False)],[a,dict(op='layer.layerMask.edit',density=63,feather=2)]):
            yield [name],steps,1
    for name in ('stack3','stack4'):
        for color in RANGES:
            for method in ('absolute','relative'):
                yield [name],[dict(new,colors=color,cyan=57,magenta=-28,yellow=9,black=-12,method=method)],1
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
