"""Compare PhotoCraft's image and canvas scaling, including PSD samples outside the canvas."""
import random
import json
import tempfile
from pathlib import Path
from struct import pack

import check_press_adjust
import check_split
from psd_tools import PSDImage
from check_press_layers import W,H,psd
from check_fx import oracle

METHODS = ('nearest','bilinear','bicubic','bicubicSmoother','bicubicSharper','bicubicAutomatic','lanczos')
ANCHORS = ('topLeft','top','topRight','left','center','right','bottomLeft','bottom','bottomRight')


def inputs(folder):
    alpha = (b'norm',255,True,True)
    base = (b'norm',255,False,True)
    overlay = (b'mul ',173,True,True)
    def patch(i,c):
        return bytes((x*75+y*17+c*21)%256 if 7<=x<64 and 6<=y<45 else 0
                     for y in range(H) for x in range(W))
    for name,layers in [('alpha',[alpha]),('background',[base]),('stack',[alpha,overlay]),
                        ('masked',[alpha,overlay]),('edge',[alpha,overlay]),('patch',[alpha])]:
        mask = None
        if name in ('masked','edge'):
            x,y,w,h = (0,0,W,H) if name == 'masked' else (-11,-7,W+24,H+12)
            mask = {1:(pack('>4iBBxx',y,x,y+h,x+w,255,0),random.Random(95).randbytes(w*h))}
        (folder/f'{name}.psd').write_bytes(psd(layers,mask,colors=3,pattern=patch if name=='patch' else None))


def cases():
    size = dict(op='image.imageSize')
    canvas = dict(op='image.canvasSize')
    for name in ('alpha','background','stack','masked','edge','patch'):
        for method in METHODS:
            for w,h in ((89,63),(37,27),(29,74),(73,72),(11,6),(146,102)):
                yield [name],[dict(size,width=w,height=h,resample=method)],1
        for params in (dict(width=101),dict(height=37),dict(percent=50),dict(percent=110,width=96),
                       dict(width=48.5,height=39.7),dict(width=33,resample='none'),dict(width=73,height=51)):
            yield [name],[dict(size,**params)],1
        for anchor in ANCHORS:
            grow = dict(canvas,width=90,height=64,anchor=anchor)
            shrink = dict(canvas,width=44,height=32,anchor=anchor)
            for steps in ([grow],[shrink],[shrink,grow]):
                yield [name],steps,1
        for params in (dict(relative=True,width=-5,height=9),dict(units='percent',width=118,height=80),
                       dict(units='percent',relative=True,width=7,height=-13),dict(width=73),dict(height=79)):
            yield [name],[dict(canvas,**params)],1
        for color in ('white','black','gray','foreground','background','transparent'):
            yield [name],[dict(canvas,width=94,height=60,extensionColor=color)],1
        for method in METHODS:
            yield [name],[dict(canvas,width=52,height=40),dict(size,width=78,height=60,resample=method),
                          dict(canvas,width=124,height=89)],1


def fixture(folder):
    check_press_adjust.fixture(folder,inputs,cases,lambda i,steps:True)


def records(path):
    # No clipping or default padding: compare complete world rectangles,
    # including hidden colors, the mask default, and omitted alpha planes.
    def layer_data(layer):
        channels = {}
        for c,data in zip(layer._record.channel_info,layer._channels,strict=True):
            box = layer.mask.bbox if c.id == -2 else layer.bbox
            x,y,right,bottom = box
            channels[int(c.id)] = (box,data.get_data(right-x,bottom-y,8))
        return (layer.name,layer.visible,layer.opacity,layer.blend_mode,
                layer._record.flags.transparency_protected,
                layer.tagged_blocks.get_data(b'lspf'),
                layer.mask.background_color if layer.has_mask() else None,channels)
    return [layer_data(l) for l in PSDImage.open(path)]


def compare(folder, cases=cases):
    refs = json.loads((folder/'rounded.json').read_text())
    check_split.compare(folder,cases,None,refs)
    # PhotoCraft emits an explicit alpha plane when reopening an opaque
    # Background with a stored rectangle extending beyond the canvas.
    jobs = list(cases())
    for i in range(len(jobs)):
        name = f'{i}-0'
        assert records(folder/f'{name}.psd') == records(folder/f'{name}.ref.psd'),name
        reopened = records(folder/refs[name])
        for file in (f'{name}.import.psd',f'{i+len(jobs)}-0.ref.psd'):
            assert records(folder/file) == reopened,file


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
