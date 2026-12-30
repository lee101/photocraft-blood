"""PhotoCraft Light: image-adaptive RGB8 edits, CgEd layers and CMYK fallback."""
from pathlib import Path
from struct import pack
import tempfile

import check_press_adjust
import check_press_layers
from check_fx import oracle
from check_mixer import ALL,inputs as stack_inputs

KEYS = ('exposure','contrast','highlights','shadows','whites','blacks')
PRESETS = [(1.5,0,0,0,-42,58),(-.7,-36,-58,79,64,-33)]


def tags(colors):
    def key(k):
        return pack('>I',0 if len(k)==4 else len(k))+k
    for e,c,h,s,w,b in PRESETS:
        d = b'CgEd'+pack('>III4sI',16,0,0,b'null',7)
        d += key(b'brightnessMode')+b'enum'+key(b'brightnessModeType')+key(b'brightnessModeLight')
        for name,v in zip((b'Exposure',b'Cntr',b'Highlights',b'Shadows',b'Whites',b'Blacks'),(e,c,h,s,w,b)):
            d += key(name if name==b'Cntr' else b'brightness'+name)+b'doub'+pack('>d',v)
        yield b'brit'+pack('>hhhB',0,c,127,0),d


def inputs(folder):
    stack_inputs(folder,tags)
    old = check_press_layers.W,check_press_layers.H
    try:
        for w,h in ((385,93),(103,773),(384,21)):
            check_press_layers.W,check_press_layers.H = w,h
            def bars(i,cid):
                return bytes((x//13*53+y//7*37+cid*81)%256 for y in range(h) for x in range(w))
            for label,pattern in (('large',None),('bars',bars)):
                data = check_press_layers.psd([(b'norm',255,True,True)],colors=3,pattern=pattern)
                (folder/f'{label}{w}.psd').write_bytes(data)
    finally:
        check_press_layers.W,check_press_layers.H = old


def cases():
    new = dict(op='layer.newAdjustmentLayer.light')
    edit = dict(op='layer.setAdjustment')
    sel = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    for name in ('single3','stack3','opaque3','folder3'):
        for key in KEYS:
            for v in ((-.75,2) if key=='exposure' else (-90,-25,36,85)):
                yield [name],[dict(new,**{key:v})],1
        a,b = [dict(new,**dict(zip(KEYS,p))) for p in PRESETS]
        for steps in ([new],[a],[b],[a,b],[b,a],[sel,b],[dict(b,opacity=.43,mode='multiply')],
                      [b,dict(edit,exposure=1.25)],[b,dict(edit,contrast=22)],
                      [a,dict(edit,exposure=50,contrast=-1000,highlights=12.4,blacks=7)]):
            yield [name],steps,1
    for name in ('single4','stack4','opaque4','folder4'):
        for params in ({},dict(contrast=-80),dict(exposure=1,contrast=30),dict(contrast=-80,shadows=20)):
            yield [name],[dict(new,**params)],1
    for i in range(len(ALL)):
        for j in range(2):
            for case in range(4):
                yield [f'm3_{i}_{j}_{case}'],[],1
    for j in range(2):
        yield [f'm3_0_{j}_0'],[dict(edit,highlights=35,blacks=-32)],1
    for w in (385,103,384):
        for label in ('large','bars'):
            for params in (dict(highlights=-67),dict(shadows=80),dict(zip(KEYS,PRESETS[1]))):
                yield [f'{label}{w}'],[dict(new,**params)],1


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
