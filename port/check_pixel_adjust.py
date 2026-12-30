"""Image > Adjustments on RGB8 raster layers, compared to pinned PhotoCraft."""
from pathlib import Path
from struct import pack
import random
import tempfile

import check_press_adjust
from check_fx import oracle
from check_press_layers import W,H,psd

OPS = [
    ('invert',{}),
    ('posterize',dict(levels=7)),
    ('threshold',dict(level=109)),
    ('levels',dict(inBlack=22,inWhite=215,gamma=1.38,outBlack=7,outWhite=244)),
    ('curves',dict(points=[[0,14],[62,26],[155,210],[255,242]])),
    ('exposure',dict(exposure=-.8,offset=.04,gamma=1.3)),
    ('channelMixer',dict(red=[112,-30,17,4],green=[6,93,-8,-1],blue=[7,11,83,9])),
    ('colorBalance',dict(shadows=[-60,23,14],midtones=[13,-27,54],highlights=[-36,10,70])),
    ('selectiveColor',dict(colors='neutrals',cyan=45,magenta=-18,yellow=0,black=24)),
    ('photoFilter',dict(filter='cooling80',density=62)),
    ('blackWhite',dict(reds=106,greens=-23,blues=51,tint=True,tintColor='#406fba')),
]


def inputs(folder):
    for name,spec in [('opaque',[(b'norm',255,False,True)]),
                      ('alpha',[(b'norm',255,True,True)]),
                      ('stack',[(b'norm',255,True,True),(b'mul ',187,True,True)])]:
        (folder/f'{name}.psd').write_bytes(psd(spec,colors=3))
    mask = {1:(pack('>4iBBxx',0,0,H,W,255,0),random.Random(33).randbytes(W*H))}
    for colors in (3,4):
        data = psd([(b'norm',255,True,True),(b'mul ',203,False,True)],mask,
                   adjustments={1:b'nvrt'},colors=colors)
        (folder/f'mask{colors}.psd').write_bytes(data)


def cases(ops=None):
    if ops is None:
        ops = OPS
    rect = dict(op='select.rect',x=7,y=3,width=52,height=41)
    ellipse = dict(rect,ellipse=True,antiAlias=True)
    for kind,params in ops:
        a = dict(op='image.adjustments.'+kind,**params)
        for name in ('opaque','alpha','stack'):
            for steps in ([a],[rect,a],[ellipse,a],[a,a]):
                yield [name],steps,1
    for kind,params in ops:
        a = dict(op='image.adjustments.'+kind,**params)
        for name in ('opaque','alpha','stack'):
            for bits in ([0],[1],[2],[0,1],[0,2],[1,2]):
                if kind == 'selectiveColor' and len(bits) == 1:
                    # Pinned PhotoCraft rejects single-channel Selective Color.
                    continue
                target = dict(colors=bits)
                yield [name],[dict(a,target=target)],1
                yield [name],[ellipse,dict(a,target=target)],1
                yield [name],[dict(op='channel.target',colors=bits),a],1
    for kind,params in ops:
        if kind in ('channelMixer','selectiveColor','hueSaturation'):
            continue
        a = dict(op='image.adjustments.'+kind,target='mask',**params)
        for name in ('mask3','mask4'):
            for steps in ([a],[rect,a],[ellipse,a],[a,a]):
                yield [name],steps,1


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
