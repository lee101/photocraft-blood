"""Apply Image and Calculations on the pinned paint session."""
from pathlib import Path
import random
from struct import pack
import tempfile

from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

import check_split
from check_fx import oracle


def cases():
    modes = ('normal multiply screen overlay softLight hardLight darken lighten colorDodge '
             'colorBurn linearDodge linearBurn difference exclusion vividLight linearLight '
             'pinLight hardMix add subtract divide darkerColor lighterColor reflect glow '
             'negation xor').split()
    first = dict(channel='green',invert=True)
    second = dict(channel='blue')
    mask = dict(channel='red',invert=True)
    calc = dict(op='image.calculations',source1=first,source2=second)
    apply = dict(op='image.applyImage',source=first)
    select = dict(op='select.rect', x=8,y=13,width=127,height=70,ellipse=True,antiAlias=True)
    save = dict(op='select.saveSelection',name='Result')
    listing = dict(op='channel.list')
    rgb = ['rgb0']
    for mode in modes:
        m = dict(blending=mode,scale=2)
        weighted = dict(m,opacity=63,mask=mask,scale=1.7,offset=41)
        yield rgb,[dict(calc,**m),listing],1
        yield rgb,[dict(calc,**weighted,result='selection'),save],1
        yield rgb,[dict(apply,**m)],1
        yield rgb,[select,dict(apply,**weighted)],1
    for plane in ('red','green','blue','composite','transparency','selection',dict(color=2)):
        for invert in (False, True):
            source = dict(channel=plane,invert=invert)
            yield rgb,[select,dict(calc,source1=source,source2={},name='Mixed',opacity=82),listing],1
            yield rgb,[select,dict(apply,source=source,opacity=55)],1
    for target in (dict(color=1),dict(colors=[0,2]),'pixels'):
        yield rgb,[dict(apply,target=target)],1
    for ch in (dict(op='channel.new',fill='selection'),dict(op='channel.newSpot',color='#4062b4',solidity=61)):
        start = [select,ch]
        yield rgb,start+[dict(calc,source1=dict(channel=0),mask=mask),listing],1
        for spec in ({},first):
            yield rgb,start+[dict(apply,target=dict(channel=0),source=spec,blending='screen'),listing],1
    for file in ('rgb1','g2'):
        for src in ('rgb3','g1'):
            source = dict(channel='composite',document=0,invert=True)
            yield [src,file],[dict(calc,source1=source,source2={},opacity=50)],2
            yield [src,file],[dict(apply,source=source,opacity=64)],2
    yield rgb,[dict(op='image.calculations',source1Channel='red',source1Invert=True,
                    source2Channel='green',maskChannel='blue',maskInvert=True,blending='difference')],1
    yield rgb,[dict(op='image.applyImage',sourceChannel='blue',sourceInvert=True,
                    maskChannel='red',blending='add',scale=2)],1
    yield rgb,[dict(calc,result='newDocument'),listing],2
    yield rgb,[dict(calc,result='newDocument',name='Print',mask=mask,blending='screen')],2
    for mode in ('softLight','add','subtract','multiply','colorBurn','hardMix'):
        yield ['noise'],[dict(apply,source=dict(invert=True),blending=mode,scale=2)],1
        yield ['noise'],[dict(apply,source=dict(invert=True),blending=mode,opacity=67)],1
    for mode in ('normal','multiply','add','screen','softLight'):
        for preserve in (False,True):
            src = dict(layer='Paper',channel='composite',invert=True)
            yield ['layers'],[dict(apply,source=src,blending=mode,preserveTransparency=preserve,opacity=59)],1
    for layer in ('Paper','Subject',{'active':True},'merged'):
        yield ['layers'],[dict(calc,source1=dict(layer=layer,channel='red'),
                               source2=dict(layer='Paper',channel='blue'))],1
    yield rgb,[select,dict(op='select.editInQuickMaskMode',on=True),
               dict(apply,target='quickMask'),dict(op='select.editInQuickMaskMode',on=False),save],1
    yield rgb,[dict(op='channel.target',channel='blue'),dict(apply,blending='normal'),listing],1
    yield rgb,[dict(op='channel.new',fill='white'),apply,listing],1
    for mode in ('soft-light','Linear Dodge (Add)','paintNetColorBurn','paintNetColorDodge','ADD'):
        yield rgb,[dict(apply,blending=mode)],1
        yield rgb,[dict(calc,blending=mode)],1
    yield ['layers'],[dict(apply,source=dict(layer='Absent',channel='red'))],1
    yield ['rgb0','noise'],[dict(apply,mask=dict(document=0,channel='red'))],2


def fixture(folder):
    header = pack('>4sH6xHIIHHIIIH',b'8BPS',1,3,384,384,8,3,0,0,0,0)
    (folder/'noise.psd').write_bytes(header+random.Random(73).randbytes(384*384*3))
    layers = PSDImage.new('RGB',(173,101))
    PixelLayer.frompil(Image.new('RGB',(173,101),(80,122,231)),layers,'Paper')
    PixelLayer.frompil(Image.new('RGB',(81,45),(9,220,71)),layers,'Subject',left=48,top=27)
    layers.save(folder/'layers.psd')
    check_split.fixture(folder,cases)


def compare(folder):
    check_split.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
