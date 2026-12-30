"""RGB and CMYK Photo Filter: presets, custom colors and PSD v2/v3."""
from pathlib import Path
import random
from struct import pack
import tempfile

import check_press_adjust
from check_fx import oracle
from check_mixer import ALL,inputs as stack_inputs
from check_press_layers import H,W,psd

PRESETS = ('warming85 warmingLBA warming81 cooling80 coolingLBB cooling82 red orange '
           'yellow green cyan blue violet magenta sepia deepRed deepBlue deepEmerald '
           'deepYellow underwater').split()


def tags(colors):
    for keep in (False,True):
        yield b'phfl'+pack('>6HIB3x',2,0,58512,14627,36097,0,64,keep)


def special():
    for xyz in ((15548,12029,0),(24191,25002,3827),(32768,32768,32768)):
        yield b'phfl'+pack('>H4IBx',3,*xyz,60,1)
    for space,values in ((8,[1456,0,0,0]),(7,[6300,3400,-1200,0]),(2,[45671,32000,61718,54321])):
        yield b'phfl'+pack('>6HIB3x',2,space,*(v&65535 for v in values),73,0)


def boundaries():
    for seed,density in enumerate((1,7,19,36,49,73,92,100)):
        color = random.Random(400+seed).sample(range(65536),3)
        tag = b'phfl'+pack('>6HIB3x',2,0,*color,0,density,1)
        for colors in (3,4):
            for mode in (b'dkCl',b'lgCl'):
                for clip in (False,True):
                    name = f'tie-{seed}-{colors}-{mode.decode()}-{int(clip)}'
                    yield name,seed,colors,mode,clip,tag


def inputs(folder):
    stack_inputs(folder,tags)
    for colors in (3,4):
        for j,tag in enumerate(special()):
            data = psd([(b'norm',255,True,True),(b'norm',255,False,True)],adjustments={1:tag},colors=colors)
            (folder/f'color{colors}_{j}.psd').write_bytes(data)
    for name,seed,colors,mode,clip,tag in boundaries():
        rng = random.Random(1000+seed)
        data = psd([(b'norm',255,True,True),(b'mul ',187,True,True),(mode,255,False,True)],
                   clipped=(2,) if clip else (),pattern=lambda i,c: rng.randbytes(W*H),
                   adjustments={2:tag},colors=colors)
        (folder/f'{name}.psd').write_bytes(data)


def cases():
    for colors in (3,4):
        for i in range(len(ALL)):
            for j,_ in enumerate(tags(colors)):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
    new = dict(op='layer.newAdjustmentLayer.photoFilter')
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    a = dict(new,color='#4b72fc',density=58,preserveLuminosity=False)
    for name in ('single3','stack3','opaque3','folder3','single4','stack4','opaque4','folder4','normal4'):
        for steps in ([new],[a],[select,a],[a,dict(edit,filter='sepia')],
                      [a,dict(edit,density=52.6)],[a,dict(edit,preserveLuminosity=True)],
                      [a,dict(edit,color=[.34,.072,.521])],[dict(a,filter='red',density=104)],
                      [dict(a,opacity=.413,mode='multiply')],[a,dict(op='layer.layerMask.delete')],
                      [a,dict(op='layer.hideLayers')],[a,dict(op='layer.newAdjustmentLayer.invert')],
                      [a,new],[a,dict(op='layer.layerMask.edit',density=63,feather=2)]):
            yield [name],steps,1
    for name in ('stack3','stack4'):
        for preset in PRESETS:
            yield [name],[dict(new,filter=preset,density=73)],1
    for j in range(2):
        yield [f'plain{j}'],[],1
    for colors in (3,4):
        for j,_ in enumerate(special()):
            yield [f'color{colors}_{j}'],[],1
    for name,*_ in boundaries():
        yield [name],[],1


def fixture(folder):
    names = [names[0] for names,_,_ in cases()]
    def rounded(i,steps):
        return names[i].startswith('color') or any(isinstance(s.get('color'),list) or
            isinstance(s.get('density'),float) for s in steps)
    check_press_adjust.fixture(folder,inputs,cases,rounded)


def compare(folder):
    # Finish both round trips and the layer checks even when a luminosity
    # tie flips an entire pixel. Do not allow a channel tolerance here.
    differences = []
    check_press_adjust.compare(folder,cases,differences)
    if differences:
        for detail in differences:
            print(detail)
        raise AssertionError(f'{len(differences)} non-identical merged planes')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
