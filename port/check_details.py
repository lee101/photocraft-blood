"""Preserve Details, Automatic, anti-ringing and Reduce Noise PSD exchange."""
import tempfile
from pathlib import Path

import check_image_size
import check_press_adjust
from check_fx import oracle
from check_press_layers import W, H, psd


def inputs(folder):
    check_image_size.inputs(folder)
    def pattern(i,c):
        def sample(x,y):
            if c == -1:
                return (0,1,255,128,0,0,255)[(x//5+y//9)%7]
            return ((x*47+y*33+c*51)%256 if c else 255*((x+y)%2))
        return bytes(sample(x,y) for y in range(H) for x in range(W))
    (folder/'fringe.psd').write_bytes(psd([(b'norm',255,True,True)],colors=3,pattern=pattern))


def cases():
    for name in ('alpha','background','stack','masked','edge','patch','fringe'):
        for method in ('preserveDetails','automatic'):
            def size(w,h,noise=0):
                return dict(op='image.imageSize',width=w,height=h,resample=method,noise=noise)
            for w,h in ((89,63),(37,27),(29,74),(73,72),(11,6),(146,102),
                        (146,101),(147,102),(219,153),(105,51),(264,63),(97,257)):
                yield [name],[size(w,h)],1
            for w,h in ((89,63),(146,102),(123,33),(37,27)):
                for noise in (1,43,100):
                    yield [name],[size(w,h,noise)],1
            for noise in (0,80):
                yield [name],[dict(op='image.canvasSize',width=52,height=40),
                              size(104,80,noise),dict(op='image.canvasSize',width=160,height=120)],1
                yield [name],[size(146,102,noise),size(87,97,noise)],1


def fixture(folder):
    check_press_adjust.fixture(folder,inputs,cases,lambda i,steps:True)


def compare(folder):
    check_image_size.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
