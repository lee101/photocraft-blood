"""Joint RGB and alpha targets against the pinned PhotoCraft paint session."""
from pathlib import Path
import tempfile

from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

import check_components
from check_fx import oracle


def cases():
    listing = dict(op='channel.list')
    def target(channel,extend=False):
        return dict(op='channel.target',channel=channel,extend=extend)
    a = target(dict(alpha=0),True)
    select = dict(op='select.rect',x=25,y=22,width=108,height=54,ellipse=True,antiAlias=True)
    brush = dict(op='paint.stroke',color='#2f70ac',points=[[5,6],[98,57],[101,92]],
                 size=21,hardness=.45,opacity=.72,flow=.6,seed=19)
    eraser = dict(op='paint.stroke',erase=True,points=[[122,16],[39,78]],size=35)
    for kind in ('masked','selected'):
        new = dict(op='channel.new',name='Joint',indicates=kind,fill='white')
        for name in ('red','green','blue','composite'):
            join = [new,target(name),a,listing]
            reverse = [new,target(name,True),listing]
            for start in (join,reverse):
                for paint in (brush,eraser,dict(op='edit.fill',color='#351099',opacity=68)):
                    yield 'rgb',start+[paint,listing]
                    yield 'rgb',start+[select,paint,listing]
                yield 'rgb',start+[brush,eraser,listing]
            for explicit in (dict(color=1),dict(colors=[1,2]),dict(colors=[0,1,2])):
                yield 'rgb',join+[dict(brush,target=explicit),listing]
            for other in ('red','green','blue','composite'):
                yield 'rgb',join+[target(other,True),listing,brush,listing]
            yield 'rgb',join+[target('Joint',True),listing,brush,listing]
            yield 'rgb',join+[dict(op='channel.setVisible',channel=0),brush,listing]
            yield 'rgb',join+[dict(op='channel.options',channel=0,indicates='spot'),listing]
            yield 'rgb',join+[dict(op='select.editInQuickMaskMode'),listing,
                              dict(op='select.editInQuickMaskMode'),listing]
            for extra in (dict(op='channel.newSpot'),dict(op='channel.duplicate',channel=0)):
                moved = join+[extra,dict(op='channel.move',channel=0,to=1),listing]
                for delete in (0,1):
                    yield 'rgb',moved+[dict(op='channel.delete',channel=delete),listing,brush,listing]
            for pair in ([0,1],[0,2],[1,2]):
                yield 'rgb',[new,dict(op='channel.target',colors=pair),a,listing,brush,eraser,listing]
        yield 'rgb',[dict(new,fill='black'),target('composite',True),eraser,listing]

    merge = dict(op='channel.mergeSpot')
    for solidity in (0,1,35,50,80,100):
        for color in ('#ff0000','#8041a9','#000000','#31b89c'):
            spot = dict(op='channel.newSpot',name='Varnish',color=color,solidity=solidity)
            yield 'rgb',[dict(op='select.all'),spot,merge,listing]
            yield 'rgb',[select,spot,dict(merge,channel='Varnish'),listing]
            yield 'rgb',[new,select,spot,target(dict(alpha=1)),brush,merge,listing]
            yield 'rgb',[new,spot,dict(spot,name='Second'),dict(merge,channel=1),listing]
    for solidity in (0,35,80,100):
        for color in ('#ff0000','#8041a9','#31b89c'):
            spot = dict(op='channel.newSpot',color=color,solidity=solidity)
            yield 'layers',[select,spot,merge,listing]
    for index in range(4):
        yield 'mixed',[dict(merge,channel=index),listing]
        yield 'mixed',[dict(merge,channel=index),dict(op='image.mode.rgb'),listing]
    for index in range(3):
        yield 'rgb',[dict(op='image.mode.multichannel'),dict(merge,channel=index),listing]


def fixture(folder):
    layers = PSDImage.new('RGB',(173,101))
    PixelLayer.frompil(Image.new('RGB',(173,101),(80,122,231)),layers,'Paper')
    PixelLayer.frompil(Image.new('RGB',(81,45),(9,220,71)),layers,'Subject',left=48,top=27)
    layers.save(folder/'layers.psd')
    check_components.fixture(folder,cases)


def compare(folder):
    check_components.compare(folder,cases)
    for i,(src,steps) in enumerate(cases()):
        if src == 'layers':
            for suffix in ('psd','ref.psd','import.psd'):
                assert len(PSDImage.open(folder/f'{i}.{suffix}')) <= 1, (i,suffix,'flatten')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'channels','engine-paint')
        compare(folder)
