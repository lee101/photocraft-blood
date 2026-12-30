"""Compare Blur Gallery with the live PhotoCraft engine and retained smart edits."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture

TILT = 'filter.blurGallery.tiltShift'
IRIS = 'filter.blurGallery.irisBlur'
FIELD = 'filter.blurGallery.fieldBlur'


def jobs():
    for op in (TILT,IRIS,FIELD):
        first = dict(op=op,blur=7.5,centerX=.3,centerY=.68)
        for src in ('object','pixels'):
            yield src,[dict(op=op)]
            for r in (0,.25,.49,.5,.75,1,1.5,2.5,5,14.75,33,64,115.5,500):
                yield src,[dict(first,blur=r)]
        for src in ('wide','masked'):
            yield src,[first]
        for replace in (True,False):
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=dict(blur=12,centerY=.75))]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
    for src in ('pixels','object'):
        for angle in (-90,-37.5,0,23.75,90):
            yield src,[dict(op=TILT,angle=angle,focus=.05,transition=.37,centerX=.41,centerY=.23)]
            yield src,[dict(op=IRIS,radiusX=.65,radiusY=.3,angle=angle,roundness=67.5,feather=.11)]
        for pins in ([dict(x=.1,y=.15,blur=1),dict(x=.92,y=.75,blur=31)],
                     [dict(blur=2),dict(blur=36)],
                     [dict(x=.2,blur=0),dict(x=.45,blur=23),dict(x=.8,y=.6,blur=45)]):
            yield src,[dict(op=FIELD,pins=pins)]
        iris = [dict(x=.25,radiusX=.2,radiusY=.4,angle=45,blur=8),dict(x=.75,blur=21,roundness=100)]
        yield src,[dict(op=IRIS,pins=iris)]
    for op in (IRIS,FIELD):
        yield 'object',[dict(op=op),dict(op=detail.EDIT,params=dict(pins=[dict(x=.32,blur=3),dict(x=.8,blur=20)]))]
    yield 'object',[dict(op=IRIS),dict(op='filter.blur.boxBlur',radius=2),dict(op=TILT),dict(op=FIELD)]


    for op in (TILT,IRIS,FIELD):
        for space in ('object','canvas'):
            first = dict(op=op,pinSpace=space,centerX=.24,centerY=.31,blur=5)
            if op == FIELD:
                first['pins'] = [dict(x=.1,y=.15,blur=0),dict(x=.91,y=.8,blur=12)]
            yield 'inset',[first]
            yield 'inset',[first,dict(op=detail.EDIT,replace=True,params=dict(blur=9))]
        yield 'inset',[dict(op='filter.blur.boxBlur',radius=3),dict(op=op)]
    yield 'inset',[dict(op=IRIS),dict(op=detail.EDIT,params=dict(pinSpace='canvas'))]


def prepare(folder):
    from PIL import Image
    with Image.open(folder/'detail.png') as im:
        crop = Image.new('RGBA',im.size)
        crop.paste(im.crop((7,13,52,38)),(7,13))
        crop.save(folder/'inset.png')
    detail.run(folder,[dict(op='smart.place',path='inset.png',quad=[0,0,64,0,64,48,0,48]),
                       dict(op='save',path='inset.psd')])


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=op,blur=b) for op in (TILT,IRIS,FIELD) for b in (-1,501)]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')})
    for i,(src,steps) in enumerate(jobs()):
        if src == 'pixels':
            continue
        assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes()
        assert b'openShopFiltersV1' not in (folder/f'{i}.ref.psd').read_bytes()
        # The upstream reader can display the full cached result despite
        # not retaining the Blur Gallery entry on its next re-render.
        assert (folder/f'{i}.cache.rgba').read_bytes() == (folder/f'{i}.live.rgba').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
