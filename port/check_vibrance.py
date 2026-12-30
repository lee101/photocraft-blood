"""Vibrance: measured vs legacy RGB8, CMYK8 and editable vibA records."""
from pathlib import Path
from struct import pack
import tempfile

import check_press_adjust
from check_fx import oracle
from check_mixer import ALL,inputs as stack_inputs


def tags(colors):
    for modern in (False,True):
        d = b'vibA'+pack('>III4sI',16,0,0,b'null',3 if modern else 2)
        d += pack('>I',11)+b'temperaturelong'+pack('>i',35)
        if modern:
            d += pack('>I',9)+b'useLegacybool'+bytes(1)
        yield d+pack('>I',8)+b'vibrancelong'+pack('>i',47)


def inputs(folder):
    stack_inputs(folder,tags)


def cases():
    new = dict(op='layer.newAdjustmentLayer.vibrance')
    pixel = dict(op='image.adjustments.vibrance')
    edit = dict(op='layer.setAdjustment')
    sel = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    for colors in (3,4):
        # PhotoCraft disables Vibrance creation in CMYK, but can open vibA.
        for base in (('single','stack','opaque','folder') if colors==3 else ()):
            name = base+str(colors)
            for k in ('vibrance','saturation','temperature','tint'):
                for v in (-77,53):
                    yield [name],[dict(new,**{k:v})],1
            mixed = dict(vibrance=67,saturation=-43,temperature=55,tint=-22)
            a,b = dict(new,**mixed),dict(new,vibrance=-36,tint=39)
            for steps in ([new],[a],[a,b],[sel,b],[dict(b,opacity=.43,mode='multiply')],
                          [b,dict(edit,useLegacy=True)],[a,dict(edit,tint=17)],
                          [dict(new,useLegacy=True,vibrance=58)],[dict(new,useLegacy=True,saturation=-100)],
                          [b,dict(edit,temperature=-140,tint=150,vibrance=10)]):
                yield [name],steps,1
            if base!='folder':
                for params in (mixed,dict(vibrance=53),dict(saturation=-77),dict(temperature=15,tint=67)):
                    for steps in ([dict(pixel,**params)],[sel,dict(pixel,**params)]):
                        yield [name],steps,1
        for i in range(len(ALL)):
            for j in range(2):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
        for j in range(2):
            yield [f'm{colors}_0_{j}_0'],[dict(edit,saturation=39)],1
    for params in ({},dict(vibrance=44),dict(saturation=-42),dict(vibrance=-31,saturation=47,useLegacy=True)):
        for sample in (dict(color=[.25,.25,.25]),dict(color=[.61,.45,.38]),dict(at=[15,28]),
                       dict(at=[11.6,4.2],size=5),dict(at=[71,50],size=11,zoom=.4)):
            for name in ('single3','stack3','opaque3','folder3'):
                yield [name],[dict(new,tint=23),dict(edit,eyedropper=dict(point='whiteBalance',**sample),**params)],1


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
