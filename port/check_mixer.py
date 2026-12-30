"""Native RGB and CMYK Channel Mixer rendering and editable PSD exchange."""
from pathlib import Path
import random
from struct import pack
import tempfile

import check_press_adjust
from check_fx import oracle
from check_press_clip import ALL
from check_press_group import source
from check_press_layers import W,H,psd


RGB = [[112,-23,8,3],[17,88,-12,-9],[-40,30,80,12]]
CMYK = [[94,11,-13,20,-4],[-6,104,12,3,9],[12,-16,90,13,0],[7,10,15,65,-5]]


def tags(colors):
    rows = RGB if colors==3 else CMYK
    if colors==3:
        rows = [r[:3]+[0,r[3]] for r in rows]
        rows.append(rows[0])
    for mono in (False,True):
        yield b'mixr'+pack('>HH',1,mono)+b''.join(pack('>5h',*r) for r in rows)


def inputs(folder,settings=tags):
    base = (b'norm',255,True,True)
    overlay = (b'mul ',187,True,True)
    mask = {2:(pack('>4iBBxx',0,0,H,W,255,0),random.Random(42).randbytes(W*H))}
    for colors in (3,4):
        for name,spec in [('single',[base]),('stack',[base,overlay]),
                          ('opaque',[(b'norm',255,False,True),overlay])]:
            (folder/f'{name}{colors}.psd').write_bytes(psd(spec,colors=colors))
        (folder/f'folder{colors}.psd').write_bytes(source(b'pass',True,True,True,True,colors=colors))
        if colors==4:
            normal = (b'norm',187,True,True)
            (folder/'normal4.psd').write_bytes(psd([base,normal],colors=4))
            for j,tag in enumerate(settings(4)):
                (folder/f'plain{j}.psd').write_bytes(psd(
                    [base,normal,normal],mask,fills={2:113},adjustments={2:tag}))
        for i,mode in enumerate(ALL):
            for j,tag in enumerate(settings(colors)):
                for case in range(4):
                    spec = [base,overlay,(mode,183,False,True)]
                    if case==3:
                        spec.append((b'over',172,True,True))
                    data = psd(spec,mask if case%2 else None,(case,) if case>=2 else (),
                               {2:113} if case==1 else None,adjustments={2:tag},colors=colors)
                    (folder/f'm{colors}_{i}_{j}_{case}.psd').write_bytes(data)


def cases():
    for colors in (3,4):
        for i in range(len(ALL)):
            for j,_ in enumerate(tags(colors)):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
    new = dict(op='layer.newAdjustmentLayer.channelMixer')
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    for colors in (3,4):
        rows = RGB if colors==3 else CMYK
        keys = ['red','green','blue'] if colors==3 else ['cyan','magenta','yellow','black']
        a = dict(new,**dict(zip(keys,rows)))
        for name in ('single','stack','opaque','folder'):
            for steps in ([new],[a],[select,a],[a,dict(edit,**{keys[-1]:rows[0]})],
                          [a,dict(edit,gray=rows[-1])],[dict(a,opacity=.413,mode='multiply',name='Proof')],
                          [a,dict(edit,**{keys[1]:[220,-13.5,3.5,-240,10][:colors+1]})],
                          [a,dict(op='layer.layerMask.delete')],[a,dict(op='layer.hideLayers')],
                          [a,dict(op='layer.newAdjustmentLayer.invert')],[a,a]):
                yield [name+str(colors)],steps,1
            if colors==3:
                for steps in ([dict(new,monochrome=True)],[a,dict(edit,monochrome=True)],
                              [dict(new,monochrome=True,gray=[35,15,50,-7])],
                              [a,dict(edit,monochrome=True),dict(edit,monochrome=False)]):
                    yield [name+str(colors)],steps,1
    for j in range(2):
        yield [f'plain{j}'],[],1
    a = dict(new,cyan=CMYK[0],magenta=CMYK[1],yellow=CMYK[2],black=CMYK[3])
    for steps in ([a],[a,a],[select,dict(a,opacity=.413)],[a,dict(op='layer.newAdjustmentLayer.levels',gamma=1.7)],
                  [a,dict(op='layer.layerMask.edit',density=63,feather=2)]):
        yield ['normal4'],steps,1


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
