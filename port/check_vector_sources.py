"""Vector-path channels vs the pinned session, independent of display effects."""
from pathlib import Path
import tempfile

from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

import check_split
from check_fx import oracle
from check_vector import curve, rect


def cases():
    save = dict(op='select.saveSelection')
    listing = dict(op='channel.list')
    select = dict(op='select.rect',x=21,y=14,width=168,height=170,ellipse=True,antiAlias=True)
    for f in ('rect','curve','disabled','inverted','effects','compound','hide','reveal'):
        v = dict(channel='vectorMask')
        for invert in (False, True):
            spec = dict(v,document=0,invert=invert)
            src = ['%s'%f,'plain']
            yield src,[dict(op='image.calculations',source1=spec,source2=dict(channel='red'),
                            blending='normal'),listing],2
            yield src,[dict(op='image.applyImage',source=spec,blending='screen',opacity=69)],2
            yield src,[dict(op='image.applyImage',sourceChannel='green',mask=spec,blending='normal')],2
            yield src,[dict(op='image.calculations',source1Channel='green',source2Channel='red',
                            mask=dict(spec,layer='Path'),blending='difference')],2
            yield [f],[dict(op='channel.duplicate',invert=invert,**v),listing],1
            yield [f],[dict(op='channel.duplicate',document='new',invert=invert,**v)],2
            load = dict(op='select.loadSelection',channel='vectorMask',invert=invert)
            if not (f == 'reveal' and invert):
                yield [f],[load,save],1
            if f in ('curve','inverted','compound'):
                for op in ('add','subtract','intersect'):
                    yield src,[select,dict(load,document=0,operation=op),save],2


def fixture(folder):
    rgb = Image.new('RGB',(256,256),(49,138,209))
    layers = PSDImage.new('RGB',rgb.size)
    for title in ('Paper','Path'):
        PixelLayer.frompil(rgb,layers,title)
    layers.save(folder/'plain.psd')
    for name in ('rect','curve','disabled','inverted','effects','compound','hide','reveal'):
        parts = [dict(knots=rect)] if name=='rect' else [curve]
        if name=='compound':
            parts.append(dict(knots=rect,op='exclude'))
        add = dict(op='layer.vectorMask.add',path=dict(subpaths=parts))
        extra = []
        if name in ('hide','reveal'):
            add = dict(op='layer.vectorMask.'+name+'All')
        if name in ('disabled','effects','inverted'):
            extra = [dict(op='layer.vectorMask.edit',enabled=name!='disabled',
                          invert=name=='inverted',density=40,feather=3.25)]
        check_split.run(folder,[dict(op='open',path='plain.psd'),add,*extra,
                                dict(op='save',path=name+'.psd')])
    check_split.fixture(folder,cases)


def compare(folder):
    check_split.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
