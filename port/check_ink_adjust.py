"""CMYK8 Image adjustments: process samples, transparency and merged PSD."""
from pathlib import Path
import random
import tempfile

import check_press_adjust
from check_fx import oracle
from check_mixer import CMYK
from check_pixel_adjust import OPS
from check_press_layers import W,H,psd
from check_press_tones import MASTER,CYAN,BLACK


def inputs(folder):
    for name,spec in [('opaque',[(b'norm',255,False,True)]),
                      ('alpha',[(b'norm',255,True,True)]),
                      ('stack',[(b'norm',255,True,True),(b'mul ',187,True,True)])]:
        data = psd(spec)
        if name == 'opaque':
            rng = random.Random(73)
            data = data[:-4*W*H]+b''.join(rng.randbytes(W*H) for _ in range(4))
        (folder/f'{name}.psd').write_bytes(data)


def cases():
    rect = dict(op='select.rect',x=7,y=3,width=52,height=41)
    ellipse = dict(rect,ellipse=True,antiAlias=True)
    for kind,params in OPS:
        if kind in ('exposure','blackWhite'):
            continue
        if kind == 'channelMixer':
            params = dict(zip(('cyan','magenta','yellow','black'),CMYK))
        a = dict(op='image.adjustments.'+kind,**params)
        for name in ('opaque','alpha','stack'):
            for steps in ([a],[rect,a],[ellipse,a],[a,a]):
                yield [name],steps,1
            for group in range(1,15):
                bits = [i for i in range(4) if group & (1<<i)]
                if kind == 'selectiveColor' and len(bits) == 1:
                    continue
                yield [name],[ellipse,dict(a,target=dict(colors=bits))],1
                yield [name],[dict(op='channel.target',colors=bits),a],1
    for a in (dict(op='image.adjustments.levels',inBlack=12,gamma=1.18,
                   cyan=dict(gamma=.72),black=dict(outBlack=34,outWhite=209)),
              dict(op='image.adjustments.curves',points=MASTER,cyan=CYAN,black=BLACK)):
        for name in ('opaque','alpha','stack'):
            for target in ('pixels',dict(color=3),dict(colors=[0,3])):
                yield [name],[ellipse,dict(a,target=target)],1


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
