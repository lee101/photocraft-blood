"""Compare Lab8 paint, channel eyes, targets, selections and PSD samples."""
from pathlib import Path
import tempfile

import check_lab
from check_fx import oracle


def cases():
    listing = dict(op='channel.list')
    fill = dict(op='edit.fill',color='#4288c4')
    brush = dict(op='paint.stroke',points=[[11,13],[69,57],[161,46]],size=21,seed=7,color='#4288c4')
    select = dict(op='select.rect',x=25,y=9,width=111,height=65,ellipse=True,antiAlias=True)
    for target in (None,{'color':0},{'color':1},{'color':2},{'colors':[0,2]},{'colors':[1,2]}):
        for action in (fill,brush):
            cmd = dict(action,target=target) if target else action
            for color in ('#4288c4','#ff0000','#ffffff','#000000','#11ed54'):
                yield ['lab0'], [dict(cmd,color=color)], 1
            yield ['lab2'], [select,cmd], 1
            partial = dict(cmd,opacity=43) if action == fill else dict(cmd,opacity=.43,hardness=.62,flow=.47)
            yield ['noise9'], [partial], 1
            yield ['lab3'], [select,partial], 1
        erase = dict(brush,erase=True)
        if target:
            erase['target'] = target
        yield ['lab0'], [erase], 1
    for name in ('Lightness','a','b'):
        target = dict(op='channel.target',channel=name)
        yield ['lab0'], [target,listing], 1
        yield ['lab0'], [target,brush,listing], 1
        yield ['lab0'], [target,fill,listing], 1
        yield ['lab0'], [dict(op='channel.setVisible',channel=name,visible=False),listing], 1
        yield ['lab0'], [dict(op='channel.duplicate',channel=name),listing], 1
        yield ['lab0'], [dict(op='select.loadSelection',channel=name),dict(op='channel.new',fill='selection')], 1
    for indices in ([0,1],[0,2],[1,2]):
        yield ['lab1'], [dict(op='channel.target',colors=indices),listing,brush,listing], 1
    for action in (brush,fill):
        yield ['rgb1'], [dict(op='image.mode.lab'),action,dict(op='image.mode.rgb')], 1
        yield ['rgb1'], [dict(op='channel.split'),dict(op='channel.merge',mode='lab'),action], 1
        yield ['lab1'], [action,dict(op='channel.split')], 3
    modes = ('multiply screen overlay softLight hardLight linearDodge linearBurn vividLight '
             'linearLight pinLight hardMix darkerColor lighterColor hue saturation color luminosity dissolve')
    for mode in modes.split():
        cmd = dict(fill,mode=mode,color='#4187a3')
        yield ['lab0'], [cmd], 1
        yield ['lab1'], [select,dict(cmd,opacity=71)], 1
        yield ['lab3'], [dict(cmd,target={'colors':[0,2]},opacity=55)], 1
    for name in ('Lightness','a','b','composite'):
        joint = [dict(op='channel.new',name='Joint',fill='white'),
                 dict(op='channel.target',channel=name),
                 dict(op='channel.target',channel=dict(alpha=0),extend=True),listing]
        for action in (brush,dict(brush,erase=True),fill):
            yield ['lab2'], joint+[select,action,listing], 1
    for mode in ('multiply','hardLight','color','luminosity','dissolve','normal'):
        base = [dict(fill,color='#a65112'),dict(brush,color='#27aaff',opacity=.72),select]
        yield ['lab2'], base+[dict(fill,mode=mode,color='#cc33ff',opacity=66.5)], 1
        yield ['lab2'], base+[dict(fill,mode=mode,color='#cc33ff',target=dict(color=1))], 1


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
