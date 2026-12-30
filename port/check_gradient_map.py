"""Compare editable grdm blocks, interpolated stops, dither and pixel commands."""
from pathlib import Path
from struct import pack
import tempfile
import random

import check_press_adjust
import check_press_layers
import check_pixel_adjust
from check_fx import oracle
from check_mixer import ALL,inputs as stack_inputs

STOPS = [[0,'#231b4b'],[.375,'#da4721'],[1,'#fff29c']]
METHODS = ('classic','linear','perceptual','smooth','stripes')


def tags(colors):
    for rev in (0,1):
        d = b'grdm'+pack('>HBBIH',1,rev,1-rev,0,3)
        for t,c in STOPS:
            d += pack('>IIH3H4x',int(t*4096),50,0,*(x*257 for x in bytes.fromhex(c[1:])))
        d += pack('>HIIHIIHHHHHIHHIH',2,0,50,255,4096,50,255,2,0,32,0,0,0,0,2048,3)
        yield d+pack('>4H4HH',*([0]*4),*([32768]*4),0)


def inputs(folder):
    stack_inputs(folder,tags)
    check_pixel_adjust.inputs(folder)
    for colors in (3,4):
        for name,x,y,w,h,default in (
                ('negative',-20,-7,103,79,255),
                ('positive',14,18,93,46,0),
                ('apart',263,-14,13,20,128),
                ('cross',-11,9,296,257,255)):
            mask = pack('>4iBBxx',y,x,y+h,x+w,default,0)
            data = random.Random(9).randbytes(w*h)
            (folder/f'{name}{colors}.psd').write_bytes(check_press_layers.psd(
                [(b'norm',255,True,True),(b'mul ',203,False,True)],
                {1:(mask,data)},adjustments={1:b'nvrt'},colors=colors))
        def flat(i,cid):
            return bytes([255 if cid == -1 else 29+cid*36])*(check_press_layers.W*check_press_layers.H)
        (folder/f'flat{colors}.psd').write_bytes(check_press_layers.psd(
            [(b'norm',255,True,True)],colors=colors,pattern=flat))


def cases():
    new = dict(op='layer.newAdjustmentLayer.gradientMap')
    edit = dict(op='layer.setAdjustment')
    pixel = dict(op='image.adjustments.gradientMap')
    sel = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    for colors in (3,4):
        for base in ('single','stack','opaque','folder','flat'):
            name = base+str(colors)
            for op in ([new] if base=='folder' else [new,pixel]):
                for settings in ({},dict(stops=STOPS),dict(dither=True),dict(reverse=True,stops=STOPS,dither=True),
                                 dict(stops=[[.75,'#25abcd']]),dict(stops=[[.8,[.1,.7,.4]],[.1,'#020305']])):
                    yield [name],[dict(op,**settings)],1
                for method in METHODS:
                    src = dict(method=method,stops=STOPS,midpoints=[.25,.72],smoothness=.67)
                    for dither in (False,True):
                        yield [name],[dict(op,source=src,reverse=dither,dither=dither)],1
                yield [name],[sel,dict(op,stops=STOPS,dither=True)],1
            a,b = dict(new,stops=STOPS,dither=True),dict(new,reverse=True)
            for steps in ([a,b],[b,a],[a,dict(edit,reverse=True)],[a,dict(edit,dither=False)],
                          [dict(a,opacity=.43,mode='multiply')],[a,dict(edit,source=dict(method='smooth',stops=STOPS))]):
                yield [name],steps,1
        for i in range(len(ALL)):
            for j in range(2):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
        for j in range(2):
            yield [f'm{colors}_0_{j}_0'],[dict(edit,reverse=not bool(j))],1
    params = dict(stops=[[0,'#0a2078'],[1,'#da482e']],dither=True)
    for files,steps,n in check_pixel_adjust.cases([('gradientMap',params)]):
        if files[0].startswith('mask') and steps[0]['op'] != 'select.rect':
            yield files,[dict(step,dither=False) for step in steps],n
        yield files,steps,n
    a = dict(pixel,target='mask',**params)
    inv = dict(op='image.adjustments.invert',target='mask')
    for colors in (3,4):
        for base in ('negative','positive','apart','cross'):
            for steps in ([],[a],[a,a],[sel,a],[a,inv],[inv],[dict(a,dither=False)]):
                yield [base+str(colors)],steps,1


def fixture(folder):
    # PSD quantizes stop positions, colors, smoothness and midpoints.
    check_press_adjust.fixture(folder,inputs,cases,lambda i,steps:bool(steps))


def compare(folder):
    check_press_adjust.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
