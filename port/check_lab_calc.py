"""Apply Image and Calculations: native Lab layer vs float merged source."""
from pathlib import Path
import tempfile

import check_lab
from check_fx import oracle


def cases():
    listing = dict(op='channel.list')
    active = dict(active=True)
    select = dict(op='select.rect', x=8,y=13,width=127,height=70,ellipse=True,antiAlias=True)
    save = dict(op='select.saveSelection',name='Result')
    calc = dict(op='image.calculations',source1=dict(channel='a',invert=True),source2=dict(channel='b'))
    apply = dict(op='image.applyImage',source=dict(channel='Lightness'))
    mask = dict(channel='Lightness',invert=True)
    modes = ('normal multiply screen overlay softLight hardLight darken lighten colorDodge '
             'colorBurn linearDodge linearBurn difference exclusion vividLight linearLight '
             'pinLight hardMix add subtract divide reflect glow negation xor').split()
    for mode in modes:
        simple = dict(blending=mode,scale=2)
        weighted = dict(blending=mode,opacity=63,mask=mask,scale=1.7,offset=41)
        yield ['lab0'],[dict(calc,**simple),listing],1
        yield ['lab1'],[dict(calc,**weighted,result='selection'),save],1
        yield ['lab2'],[dict(apply,**simple)],1
        yield ['lab3'],[select,dict(apply,**weighted)],1
        yield ['lab0'],[dict(apply,source=dict(layer=active,invert=True),**weighted)],1
    for plane in ('Lightness','a','b','composite','Lab','transparency','selection',dict(color=2)):
        for layer in (None,active):
            source = dict(channel=plane,invert=True)
            if layer:
                source['layer'] = layer
            yield ['lab1'],[select,dict(calc,source1=source,source2={},name='Mixed',opacity=82),listing],1
            yield ['lab1'],[select,dict(apply,source=source,opacity=55)],1
    for target in (dict(color=1),dict(colors=[0,2]),'pixels'):
        yield ['lab2'],[dict(apply,target=target)],1
    for ch in (dict(op='channel.new',fill='selection'),dict(op='channel.newSpot',color='#4062b4',solidity=61)):
        start = [select,ch]
        yield ['lab2'],start+[dict(calc,source1=dict(channel=0),mask=mask),listing],1
        for spec in ({},dict(channel='b')):
            yield ['lab2'],start+[dict(apply,source=spec,target=dict(channel=0)),listing],1
    for source,dest in [('lab0','rgb1'),('rgb0','lab2'),('lab0','g0'),('g0','lab2'),('lab0','lab1')]:
        for spec in (dict(document=0),dict(document=0,layer=active,invert=True)):
            yield [source,dest],[dict(apply,source=spec,blending='subtract',scale=2)],2
            yield [source,dest],[dict(calc,source1=spec,source2={},blending='overlay')],2
    yield ['lab1'],[dict(calc,result='newDocument')],2
    yield ['rgb2'],[dict(op='image.mode.lab'),apply,calc,listing],1
    for label in ('Lab','composite'):
        for invert in (True,False):
            yield ['lab1'],[dict(op='channel.duplicate',channel=label,invert=invert),listing],1
            yield ['lab1'],[dict(op='select.loadSelection',channel=label,invert=invert),save],1
            yield ['lab1','rgb0'],[dict(op='select.loadSelection',channel=label,document=0,invert=invert),save],2
    for name in ('Lightness','a','b'):
        target = dict(op='channel.target',channel=name)
        yield ['lab1'],[target,dict(apply,source={},blending='lighterColor'),listing],1
        yield ['lab1'],[target,dict(calc,source1=dict(channel=dict(targeted=True))),listing],1
        yield ['lab0'],[dict(apply,source=dict(channel=name,layer=active),blending='add',scale=2)],1
    for mode in ('normal','multiply','softLight','linearLight','screen','overlay','add','subtract'):
        yield ['noise9'],[dict(apply,source={},blending=mode,scale=2)],1
        yield ['noise9'],[dict(calc,source1={},source2=dict(channel='a'),blending=mode,scale=2)],1


def fixture(folder):
    check_lab.fixture(folder,cases)


def compare(folder):
    check_lab.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
