"""Color to Alpha on antialiased colors, feathered selections and editable layers."""
from pathlib import Path
import struct
import tempfile
from PIL import Image

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_oil import CROSS, prepare as cross

OP = 'filter.other.colorToAlpha'
KEY = (256,12)


def jobs():
    settings = [dict(op=OP),dict(op=OP,color='#000000'),dict(op=OP,color='#fa234900'),
                dict(op=OP,color='6688cc',transparencyThreshold=.1,opacityThreshold=.75),
                dict(op=OP,color=[.2,.6,.85,.15],opacityThreshold=.5),
                dict(op=OP,color=[.5,.25,.875],transparencyThreshold=.3),
                dict(op=OP,color='#00ff00',transparencyThreshold=.45,opacityThreshold=.25),
                dict(op=OP,transparencyThreshold=1),dict(op=OP,opacityThreshold=0),
                dict(op=OP,color='#fe0080',transparencyThreshold=.011,opacityThreshold=.011)]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset','key'):
            yield src,[step]
        yield 'gray',[step]
        for blend in ('normal','multiply'):
            yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend=blend)]
        yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=14,y1=17),step]
        yield 'pixels',[dict(op='select.rect',x=11,y=5,width=42,height=31,feather=3),step]
    for step in settings[:4]:
        yield 'cross',[step]
        yield 'inset',[dict(op='filter.blur.boxBlur',radius=3),step]
    for replace in (False,True):
        for first,patch in [(settings[1],dict(transparencyThreshold=.3)),(settings[3],dict(color='#813292')),
                            (settings[4],dict(opacityThreshold=.25)),(settings[7],dict(transparencyThreshold=.01))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        yield src,[settings[0],settings[1]]
        yield src,[dict(op='filter.stylize.solarize'),settings[3]]


def prepare(folder):
    cross(folder)
    w,h = detail.SIZE
    header = struct.pack('>4sH6xHIIHHIIIH',b'8BPS',1,1,h,w,8,1,0,0,0,0)
    (folder/'gray.psd').write_bytes(header+bytes((x*17+y*33)%256 for y in range(h) for x in range(w)))
    image = Image.new('RGBA',KEY)
    for y in range(KEY[1]):
        bg = ((255,255,255),(0,0,0),(250,35,73),(102,136,204))[y%4]
        for x in range(KEY[0]):
            rgb = [round((a*x+b*(255-x))/255) for a,b in zip((14,194,92),bg)]
            image.putpixel((x,y),(*rgb,(255,128,x)[y//4]))
    image.save(folder/'key.png')
    detail.run(folder,[dict(op='open',path='key.png'),dict(op='save',path='key.psd')],size=KEY)


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=OP,color=c) for c in ('white','#12','#zzzzzz',[1,1],[1,2,0],[1,'a',0],
                                               16777215,[1,1,1,1.01],[0,0,0,0,0])]
    invalid += [dict(op=OP,**{key:v}) for key in ('transparencyThreshold','opacityThreshold')
                for v in (-.1,1.01,'1')]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare,psd_only=('gray',))


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),
                   'cross':(CROSS,'cross.png'),'key':(KEY,'key.png')},raster=('pixels','cross','key','gray'),
                   psd_only=('gray',),retained=lambda steps: True)
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','cross','key','gray'):
            assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
