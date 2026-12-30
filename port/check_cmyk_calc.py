"""Apply Image and Calculations: native CMYK layer vs float merged source."""
from pathlib import Path
import random
from struct import pack
import tempfile

import check_lab
import check_cmyk
from check_fx import oracle


def cases():
    listing = dict(op='channel.list')
    active = dict(active=True)
    select = dict(op='select.rect', x=8,y=13,width=127,height=70,ellipse=True,antiAlias=True)
    save = dict(op='select.saveSelection',name='Result')
    calc = dict(op='image.calculations',source1=dict(channel='Magenta',invert=True),source2=dict(channel='Black'))
    apply = dict(op='image.applyImage',source=dict(channel='Cyan'))
    mask = dict(channel='Cyan',invert=True)
    modes = ('normal multiply screen overlay softLight hardLight darken lighten colorDodge '
             'colorBurn linearDodge linearBurn difference exclusion vividLight linearLight '
             'pinLight hardMix add subtract divide reflect glow negation xor').split()
    for mode in modes:
        simple = dict(blending=mode,scale=2)
        weighted = dict(blending=mode,opacity=63,mask=mask,scale=1.7,offset=41)
        yield ['press0'],[dict(calc,**simple),listing],1
        yield ['press1'],[dict(calc,**weighted,result='selection'),save],1
        yield ['press2'],[dict(apply,**simple)],1
        yield ['press3'],[select,dict(apply,**weighted)],1
        yield ['press0'],[dict(apply,source=dict(layer=active,invert=True),**weighted)],1
    for plane in ('Cyan','Magenta','Yellow','Black','composite','CMYK','transparency','selection',dict(color=3)):
        for layer in (None,active):
            source = dict(channel=plane,invert=True)
            if layer:
                source['layer'] = layer
            yield ['press1'],[select,dict(calc,source1=source,source2={},name='Mixed',opacity=82),listing],1
            yield ['press1'],[select,dict(apply,source=source,opacity=55)],1
    for target in (dict(color=3),dict(colors=[0,2,3]),'pixels'):
        yield ['press2'],[dict(apply,target=target)],1
    for ch in (dict(op='channel.new',fill='selection'),dict(op='channel.newSpot',color='#4062b4',solidity=61)):
        start = [select,ch]
        yield ['press2'],start+[dict(calc,source1=dict(channel=0),mask=mask),listing],1
        for spec in ({},dict(channel='Black')):
            yield ['press2'],start+[dict(apply,source=spec,target=dict(channel=0)),listing],1
    for source,dest in [('press0','rgb1'),('rgb0','press2'),('press0','g0'),('g0','press2'),('press0','press1'),('press0','lab1'),('lab1','press0')]:
        for spec in (dict(document=0),dict(document=0,layer=active,invert=True)):
            yield [source,dest],[dict(apply,source=spec,blending='subtract',scale=2)],2
            yield [source,dest],[dict(calc,source1=spec,source2={},blending='overlay')],2
    yield ['press1'],[dict(calc,result='newDocument')],2
    yield ['rgb2'],[dict(op='image.mode.cmyk'),apply,calc,listing],1
    for label in ('CMYK','composite'):
        for invert in (True,False):
            yield ['press1'],[dict(op='channel.duplicate',channel=label,invert=invert),listing],1
            yield ['press1'],[dict(op='select.loadSelection',channel=label,invert=invert),save],1
            yield ['press1','rgb0'],[dict(op='select.loadSelection',channel=label,document=0,invert=invert),save],2
    for name in ('Cyan','Magenta','Yellow','Black'):
        target = dict(op='channel.target',channel=name)
        yield ['press1'],[target,dict(apply,source={},blending='lighterColor'),listing],1
        yield ['press1'],[target,dict(calc,source1=dict(channel=dict(targeted=True))),listing],1
        yield ['press0'],[dict(apply,source=dict(channel=name,layer=active),blending='add',scale=2)],1
    for mode in ('normal','multiply','softLight','linearLight','screen','overlay','add','subtract'):
        yield ['noise'],[dict(apply,source={},blending=mode,scale=2)],1
        yield ['noise'],[dict(calc,source1={},source2=dict(channel='Magenta'),blending=mode,scale=2)],1

    for i in range(1,16):
        target = dict(colors=[j for j in range(4) if i & (1<<j)])
        for source in ({},dict(layer=active,invert=True),dict(channel='Black')):
            yield ['noise'],[select,dict(apply,target=target,source=source,mask=mask,opacity=62)],1
    for name in ('black','noise'):
        for layer in (None,active):
            source = dict(layer=layer) if layer else {}
            yield [name],[dict(apply,source=source,preserveTransparency=True,opacity=50,blending='add',scale=2)],1
            yield [name],[dict(calc,source1=source,source2=dict(channel='Black'))],1
    for origin in ('lab1','rgb1','press2','noise','g0'):
        for layer in ({},dict(layer=active)):
            for mode in ('add','subtract'):
                cmd = dict(apply,source=dict(document=0,**layer),blending=mode,scale=2)
                for preserve in (True,False):
                    yield [origin,'press0'],[dict(cmd,preserveTransparency=preserve)],2
    for mode in ('multiply','softLight','subtract','divide'):
        for invert in (True,False):
            src = dict(document=0,layer=active,invert=invert)
            yield ['large0','large1'],[dict(apply,source=src,blending=mode,scale=2,
                                             opacity=100 if mode=='subtract' else 67,
                                             preserveTransparency=True)],2


def fixture(folder):
    header = pack('>4sH6xHIIHH14x', b'8BPS',1,4,256,512,8,4)
    for i in range(2):
        (folder/f'large{i}.psd').write_bytes(header+random.Random(i).randbytes(4*512*256))
    check_cmyk.fixture(folder,cases)


def compare(folder):
    check_lab.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
