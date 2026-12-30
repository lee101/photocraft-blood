"""Compare Surface and Radial Blur with PhotoCraft on the shared detail fixture."""
from pathlib import Path
import tempfile

from PIL import Image

import check_fx_detail as detail
from check_fx import oracle

RADIAL = 'filter.blur.radialBlur'
SURFACE = 'filter.blur.surfaceBlur'
WIDE = (525,19)


def settings():
    yield dict(op=RADIAL)
    yield dict(op=SURFACE)
    yield dict(op=RADIAL,amount=7.5,centerX=.25)
    yield dict(op=SURFACE,radius=7.25,threshold=74.5)
    for method in ('spin','zoom'):
        for quality in ('draft','good','best'):
            for amount,x,y in [(1,.5,.5),(33,.2,.75),(87,1,0),(100,0,1)]:
                yield dict(op=RADIAL,amount=amount,method=method,quality=quality,centerX=x,centerY=y)
    for radius,threshold in [(1,2),(1,255),(2.5,14),(4,3),(5,90),(6,12),(9,255),
                             (10,255),(15,20),(25.75,55),(64,100),(100,255)]:
        yield dict(op=SURFACE,radius=radius,threshold=threshold)


def jobs():
    for step in settings():
        for source in ('object','pixels'):
            yield source,[step]
    for first,patch in [(dict(op=SURFACE,radius=4.5,threshold=18),dict(threshold=55)),
                        (dict(op=RADIAL,amount=90,quality='draft',centerX=.25,centerY=.9),
                         dict(method='zoom',centerY=.35))]:
        for replace in (False,True):
            yield 'object',[first,dict(op=detail.EDIT,params=patch,replace=replace)]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        yield 'masked',[first]
    for method in ('spin','zoom'):
        for quality in ('draft','good','best'):
            yield 'wide',[dict(op=RADIAL,method=method,quality=quality,amount=100,centerX=0,centerY=.5)]
    yield 'wide',[dict(op=SURFACE,radius=10,threshold=255)]
    yield 'wide',[dict(op=SURFACE,radius=42,threshold=55)]


def wide_fixture(folder,reuse_inputs):
    if not reuse_inputs:
        w,h = WIDE
        image = Image.new('RGBA',WIDE)
        for y in range(h):
            for x in range(w):
                image.putpixel((x,y),((x*7+y)%256,(x*y)%256,255-y*10,(x*17+y)%256))
        image.save(folder/'wide.png')
        detail.run(folder,[dict(op='smart.place',path='wide.png',quad=[0,0,w,0,w,h,0,h]),
                           dict(op='save',path='wide.psd')],size=WIDE)


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=RADIAL,centerX=-.1),dict(op=RADIAL,centerY=1.1),
               dict(op=RADIAL,amount=101),dict(op=RADIAL,amount=0),dict(op=RADIAL,quality='fast'),
               dict(op=RADIAL,method='swirl'),dict(op=SURFACE,radius=101),dict(op=SURFACE,radius=0),
               dict(op=SURFACE,threshold=1),dict(op=SURFACE,threshold=256)]
    detail.fixture(folder,reuse_inputs,jobs,invalid)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png')})


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
