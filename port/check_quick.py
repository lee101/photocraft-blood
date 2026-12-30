"""Quick Mask transitions and painting against pinned PhotoCraft."""
from pathlib import Path
import tempfile

import check_channels as channels
from check_fx import oracle


def cases():
    q = dict(op='select.editInQuickMaskMode')
    listing = dict(op='channel.list')
    save = dict(op='select.saveSelection')
    a = dict(op='select.rect',x=20,y=10,width=90,height=68,ellipse=True,antiAlias=True)
    v = dict(op='channel.setVisible',channel='quickMask')
    selected = dict(op='channel.options',channel='quickMask',indicates='selected',
                    opacity=60,color='#ff2288')
    masked = dict(op='channel.options',channel='quickMask',indicates='masked')
    for src in ('rgb','mono','mixed'):
        for start in ([],[a],[dict(op='select.all')]):
            for opts in ([],[selected]):
                enter = start+opts+[q,listing]
                for color in ('#000000','#ffffff','#2c66bc'):
                    for paint in (dict(op='edit.fill',opacity=61,color=color),
                                  dict(op='paint.stroke',points=[[15,18],[138,66]],size=26,hardness=.4,color=color)):
                        if (start or opts or color!='#ffffff') and (start or not opts or color!='#000000'):
                            yield src,enter+[paint,q,save,listing]
                yield src,enter+[v,v,dict(q,on=True),masked,listing,q,dict(q,on=False),
                                 dict(op='channel.new',fill='selection'),listing]
        yield src,[a,q,dict(op='edit.fill',color='#000000'),q,dict(op='channel.new',fill='selection'),listing]
        yield src,[a,q,selected,q,save,listing]
        for opts in ([],[selected]):
            for invert in (True,False):
                copy = dict(op='channel.duplicate',channel='quickMask',invert=invert)
                load = dict(op='select.loadSelection',channel='quickMask',invert=invert)
                yield src,[a,q,*opts,copy,copy,listing,q,listing]
                for paint in (dict(op='edit.fill',target='quickMask',color='#ff0000',opacity=50),
                              dict(op='paint.stroke',target='quickMask',color='#0080fe',points=[[15,18],[138,66]])):
                    yield src,[a,q,*opts,load,paint,q,save,listing]
        for color in ('#ff0000','#00ff00','#0000ff','#2b8fa7'):
            for op in ('edit.fill','paint.stroke'):
                paint = dict(op=op,color=color)
                if op=='paint.stroke':
                    paint.update(points=[[15,18],[138,66]],size=32,hardness=.5,flow=.7)
                yield src,[a,q,paint,q,save,listing]
        for contents in ('foreground','background','gray'):
            yield src,[a,q,dict(op='edit.fill',contents=contents,opacity=70),q,save,listing]
        yield src,[a,q,dict(op='paint.stroke',points=[[15,18],[138,66]]),q,save,listing]
        yield src,[a,q,dict(op='paint.stroke',points=[[15,18],[138,66]],erase=True),q,save,listing]
    for index in range(6):
        yield 'mixed',[dict(op='channel.target',channel=index),a,q,listing,
                       dict(op='edit.fill',color='#4288c4'),q,listing,save,listing]


def fixture(folder):
    channels.fixture(folder,cases)


def compare(folder):
    channels.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'channels','engine-paint')
        compare(folder)
