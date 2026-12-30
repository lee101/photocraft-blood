"""CMYK clipping chains, nonseparable layer blends and special Fill."""
from pathlib import Path
from struct import pack
import random
import tempfile

from psd_tools import PSDImage
from psd_tools.constants import Tag
import check_split
from check_fx import oracle
from check_press_layers import psd, W, H, MODES
from check_press_mask import layers

ALL = MODES + (b'diss',b'dkCl',b'lgCl',b'hue ',b'sat ',b'colr',b'lum ')
SPECIAL = (b'div ',b'idiv',b'lddg',b'lbrn',b'vLit',b'lLit',b'hMix',b'diff')
NAMES = ('normal multiply screen overlay darken lighten softLight hardLight colorDodge colorBurn '
         'linearDodge linearBurn difference exclusion vividLight linearLight pinLight hardMix subtract '
         'divide dissolve darkerColor lighterColor hue saturation color luminosity').split()


def pattern(i,cid):
    levels = [0,1,64,127,128,170,254,255]
    return bytes(levels[(k//(3+i)+i*5+cid*3)%8] for k in range(W*H))


def inputs(folder):
    (folder/'edges.psd').write_bytes(psd([(b'norm',255,True,True),(b'norm',255,True,True),
                                          (b'norm',255,True,True)],pattern=pattern))
    masks = {i:(pack('>4iBBxx',0,0,H,W,255,0),random.Random(10+i).randbytes(W*H)) for i in (1,2)}
    for i,mode in enumerate(ALL):
        spec = [(b'norm',255,True,True),(b'over',191,True,True),(mode,157,True,True)]
        for chain in (0,1):
            stack = spec+([(b'scrn',181,True,True)] if chain else [])
            file = psd(stack,masks if chain else None,range(2,len(stack)),{1:131,2:104} if chain else {},individual=(1,))
            (folder/f'ungroup{i}_{chain}.psd').write_bytes(file)
        for flags in ('plain','clip','fill','partial','hidden','multi'):
            stack = spec.copy()
            clipped = () if flags in ('plain','fill') else (2,)
            fills = {2:93,1:201} if flags in ('partial','fill','multi') else {}
            if flags == 'hidden':
                stack[1] = (mode,213,True,False)
            if flags == 'multi':
                stack[1] = (mode,211,True,True)
                stack.append((b'mul ',205,True,True))
                clipped = (2,3)
            (folder/f'{flags}{i}.psd').write_bytes(psd(stack,masks if flags in ('multi','partial') else None,
                                                       clipped,fills))
        if mode in SPECIAL:
            for cut in (0,1):
                (folder/f'shape{i}_{cut}.psd').write_bytes(psd(spec,masks,(2,) if cut else (),{2:182},(2,)))


def cases():
    clip = dict(op='layer.createClippingMask')
    release = dict(op='layer.releaseClippingMask')
    hide = dict(op='layer.hideLayers')
    for i,mode in enumerate(ALL):
        for name,steps in [('plain',[]),('plain',[clip]),('clip',[]),('clip',[release]),
                           ('clip',[hide]),('clip',[release,clip]),('fill',[]),('partial',[]),
                           ('partial',[release]),('hidden',[]),('multi',[]),('multi',[release]),
                           ('multi',[hide]),('multi',[dict(op='channel.duplicate',channel='Black')])]:
            yield [name+str(i)],steps,1
        if mode in SPECIAL:
            for cut in (0,1):
                yield [f'shape{i}_{cut}'],[],1
    for i in (0,1,3,8,17,20,21,23,26):
        for cmd in (dict(op='paint.stroke',points=[[20,12],[35,41]],size=11,seed=7,color='#226677'),
                    dict(op='edit.fill',color='#838c55',opacity=70),
                    dict(op='image.applyImage',source=dict(channel='Cyan'),opacity=72),
                    dict(op='layer.layerMask.apply')):
            yield [f'partial{i}'],[cmd],1
    for i in range(len(ALL)):
        for chain in (0,1):
            for steps in ([],[hide],[release]):
                yield [f'ungroup{i}_{chain}'],steps,1
    for mode in NAMES:
        edit = dict(op='layer.layerStyle.blendingOptions',blend=mode)
        yield ['edges'],[edit],1
        yield ['edges'],[clip,edit],1
        yield ['edges'],[clip,dict(edit,opacity=60,fillOpacity=40)],1
        yield ['partial0'],[edit],1


def fixture(folder):
    inputs(folder)
    check_split.fixture(folder,cases)


def normalize(rows):
    for row in rows:
        if isinstance(row,dict) and set(row)=={'layers'}:
            ids = row['layers']
            assert len(ids)==1 and isinstance(ids[0],int) and ids[0]>0
            row['layers'] = ['active']
    return rows


def records(path):
    attrs = [(bool(l._record.clipping),l.fill_opacity,
              bool(l.tagged_blocks.get_data(Tag.TRANSPARENCY_SHAPES_LAYER,1)),
              bool(l.tagged_blocks.get_data(Tag.BLEND_CLIPPING_ELEMENTS,1))) for l in PSDImage.open(path)]
    return layers(path),attrs


def compare(folder):
    check_split.compare(folder,cases,normalize)
    jobs = list(cases())
    for i in range(len(jobs)):
        ref = records(folder/f'{i}-0.ref.psd')
        for path in (f'{i}-0.psd',f'{i}-0.import.psd',f'{i+len(jobs)}-0.ref.psd'):
            assert records(folder/path)==ref,path


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
