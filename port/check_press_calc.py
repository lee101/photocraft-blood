"""Layered CMYK Apply Image, Calculations and channel transfers."""
from pathlib import Path
import tempfile

import check_split
from check_fx import oracle
from check_press_layers import inputs, layers


def cases():
    active = dict(active=True)
    select = dict(op='select.rect',x=13,y=4,width=40,height=39,ellipse=True,antiAlias=True)
    save = dict(op='select.saveSelection',name='Result')
    listing = dict(op='channel.list')
    calc = dict(op='image.calculations',source1=dict(channel='Black'),source2=dict(channel='Cyan'))
    apply = dict(op='image.applyImage')
    modes = ('normal multiply screen overlay softLight hardLight darken lighten colorDodge '
             'colorBurn linearDodge linearBurn difference exclusion vividLight linearLight '
             'pinLight hardMix add subtract divide reflect glow negation xor').split()
    for mode in modes:
        cmd = dict(apply,blending=mode,scale=2)
        yield ['ink00'],[cmd],1
        yield ['ink11'],[dict(cmd,source=dict(layer='Ink',invert=True),opacity=63)],1
        yield ['three'],[select,dict(cmd,source=dict(layer=active),preserveTransparency=True,
                                   mask=dict(layer='Ink',channel='Cyan',invert=True))],1
        yield ['ink31'],[dict(calc,blending=mode,scale=2,source1=dict(layer='Ink',channel='Yellow'),
                              mask=dict(layer=active,channel='transparency'),opacity=75),listing],1
    for name in ('solo','ink00','ink11','three'):
        for channel in ('Cyan','Magenta','Yellow','Black','CMYK','transparency'):
            for layer in ('merged',active,'Ink'):
                source = dict(layer=layer,channel=channel,invert=True)
                yield [name],[dict(calc,source1=source,source2={},result='selection',opacity=67),save],1
                if channel == "transparency" and layer == "merged" and name in ("ink00","three"): continue
                yield [name],[dict(apply,source=source,opacity=43)],1
            if channel != 'transparency':
                yield [name],[dict(op='channel.duplicate',channel=channel),listing],1
                yield [name],[dict(op='select.loadSelection',channel=channel),save],1
    for i in range(1,16):
        target = dict(colors=[j for j in range(4) if i & (1<<j)])
        for keep in (True,False):
            yield ['ink31'],[select,dict(apply,target=target,source=dict(layer='Ink'),opacity=62,
                                         preserveTransparency=keep)],1
    for src,dest in (('solo','ink01'),('three','ink11'),('ink01','solo')):
        yield [src,dest],[dict(apply,source=dict(document=0),blending='subtract',scale=2)],2
        yield [src,dest],[dict(calc,source1=dict(document=0,layer=active),blending='screen')],2
    for extra in (dict(op='channel.new',fill='selection'),
                  dict(op='channel.newSpot',color='#210499',name='Coat',solidity=.7)):
        for layer in ('merged','Ink'):
            yield ['ink11'],[select,extra,dict(apply,source=dict(layer=layer),target=dict(channel=0)),listing],1
    yield ['ink11'],[dict(op='layer.hideLayers'),calc,listing],1
    yield ['solo'],[dict(op='layer.hideLayers'),calc,listing],1
    yield ['three'],[dict(calc,result='newDocument')],2


def fixture(folder):
    inputs(folder)
    check_split.fixture(folder,cases)


def compare(folder):
    check_split.compare(folder,cases)
    jobs = list(cases())
    idx = len(jobs)
    for i,(_,_,count) in enumerate(jobs):
        for j in range(count):
            stem = f'{i}-{j}'
            ref = layers(folder/(stem+'.ref.psd'))
            for path in (stem+'.psd',stem+'.import.psd',f'{idx}-0.ref.psd'):
                assert layers(folder/path)==ref,path
            idx += 1


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
