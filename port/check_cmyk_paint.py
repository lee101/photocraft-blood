"""Compare CMYK8 paint, channel eyes, targets, selections and PSD samples."""
from pathlib import Path
import tempfile

import check_lab
import check_cmyk
from check_fx import oracle


def cases():
    listing = dict(op='channel.list')
    fill = dict(op='edit.fill',color='#4288c4')
    brush = dict(op='paint.stroke',points=[[11,13],[69,57],[161,46]],size=21,seed=7,color='#4288c4')
    select = dict(op='select.rect',x=25,y=9,width=111,height=65,ellipse=True,antiAlias=True)
    for target in (None,dict(color=3),dict(colors=[0,2,3]),{'color':0},{'color':1},{'color':2},{'colors':[0,2]},{'colors':[1,2]}):
        for action in (fill,brush):
            cmd = dict(action,target=target) if target else action
            for color in ('#4288c4','#ff0000','#ffffff','#000000','#11ed54'):
                yield ['press0'], [dict(cmd,color=color)], 1
            yield ['press2'], [select,cmd], 1
            partial = dict(cmd,opacity=43) if action == fill else dict(cmd,opacity=.43,hardness=.62,flow=.47)
            yield ['noise'], [partial], 1
            yield ['press3'], [select,partial], 1
        erase = dict(brush,erase=True)
        if target:
            erase['target'] = target
        yield ['press0'], [erase], 1
    for name in ('Cyan','Magenta','Yellow','Black'):
        target = dict(op='channel.target',channel=name)
        yield ['press0'], [target,listing], 1
        yield ['press0'], [target,brush,listing], 1
        yield ['press0'], [target,fill,listing], 1
        yield ['press0'], [dict(op='channel.setVisible',channel=name,visible=False),listing], 1
        yield ['press0'], [dict(op='channel.duplicate',channel=name),listing], 1
        yield ['press0'], [dict(op='select.loadSelection',channel=name),dict(op='channel.new',fill='selection')], 1
    for indices in ([0,1],[0,2],[1,2]):
        yield ['press1'], [dict(op='channel.target',colors=indices),listing,brush,listing], 1
    for action in (brush,fill):
        yield ['rgb1'], [dict(op='image.mode.cmyk'),action,dict(op='image.mode.rgb')], 1
        yield ['press1'], [dict(op='channel.split'),dict(op='channel.merge',mode='cmyk'),action], 1
        yield ['press1'], [action,dict(op='channel.split')], 4
    modes = ('multiply screen overlay softLight hardLight linearDodge linearBurn vividLight '
             'linearLight pinLight hardMix darkerColor lighterColor hue saturation color luminosity dissolve')
    for mode in modes.split():
        cmd = dict(fill,mode=mode,color='#4187a3')
        yield ['press0'], [cmd], 1
        yield ['press1'], [select,dict(cmd,opacity=71)], 1
        yield ['press3'], [dict(cmd,target={'colors':[0,2]},opacity=55)], 1
    for ink in ([0,0,0,1],[1,0,0,0],[.5,.2,.7,.9],[0,0,0,0]):
        cmd = dict(fill,colorCmyk=ink)
        yield ['noise'], [cmd], 1
        yield ['press2'], [select,dict(cmd,opacity=53)], 1
        yield ['black'], [dict(cmd,opacity=50,target=dict(color=3))], 1
        yield ['press1'], [dict(cmd,opacity=42,mode='dissolve')], 1
    for i in range(1,16):
        group = [j for j in range(4) if i & (1<<j)]
        base = [dict(op='channel.target',colors=group)]
        for action in (fill,brush,dict(brush,erase=True)):
            yield ['black'],base+[select,action,listing],1
    for mode in ('normal','multiply','color','dissolve'):
        yield ['noise'], [brush,select,dict(fill,mode=mode,opacity=66.5)], 1
    for name in ('Cyan','Magenta','Yellow','Black','composite'):
        for extra in (dict(op='channel.new',name='Alpha',fill='white'),
                      dict(op='channel.newSpot',name='Varnish',color='#0199bb',solidity=.55)):
            target = dict(op='channel.target',channel=name)
            yield ['press2'], [extra,target,select,brush,listing], 1
            yield ['press1'], [extra,target,fill,listing], 1
    for mode in ('darken','lighten','difference','exclusion','colorDodge','colorBurn','subtract','divide'):
        cmd = dict(fill,mode=mode,color='#4187a3')
        yield ['press0'], [cmd], 1
        yield ['press1'], [select,dict(cmd,opacity=71)], 1
        yield ['press3'], [dict(cmd,target={'colors':[1,3]},opacity=55)], 1


def fixture(folder):
    check_cmyk.fixture(folder,cases)


def compare(folder):
    check_lab.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
