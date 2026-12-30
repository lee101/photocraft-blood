"""Compare RGB8 distortion filters with PhotoCraft, including embedded DspD."""
from pathlib import Path
import tempfile

from PIL import Image
import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_gallery import prepare as inset

SHEAR = 'filter.distort.shear'
ZIG = 'filter.distort.zigZag'
DISPLACE = 'filter.distort.displace'


def jobs():
    for src in ('pixels','object'):
        yield src,[dict(op=SHEAR)]
        for edge in ('wrap','repeat'):
            for amount in (-100,-39.5,.1,12,50,100):
                yield src,[dict(op=SHEAR,amount=amount,undefinedAreas=edge)]
            for points in ([[.5,.2]],[[0,0],[1,1]],[[1,0],[.7,-.6],[.3,.8],[0,0]],
                           [[.2,-.3],[.2,.9],[.7,.8],[.5,.1]]):
                yield src,[dict(op=SHEAR,points=points,undefinedAreas=edge)]
        yield src,[dict(op=ZIG)]
        for style in ('pondRipples','aroundCenter','outFromCenter'):
            for amount,ridges in ((0,5),(-100,0),(100,1),(-44,9),(60,20),(15.5,3.5)):
                yield src,[dict(op=ZIG,amount=amount,ridges=ridges,style=style)]
        for fit in ('stretch','tile'):
            for edge in ('wrap','repeat'):
                for x,y in ((10,10),(100,0),(-100,150),(999,-999),(0,-37),(12.5,-1.5)):
                    yield src,[dict(op=DISPLACE,mapPath='map.png',horizontal=x,vertical=y,
                                    fit=fit,undefinedAreas=edge)]
    for src in ('object','pixels'):
        yield src,[dict(op=DISPLACE,mapDocument=0)]
        yield src,[dict(op=DISPLACE,mapDocument=0,fit='tile',horizontal=-5,vertical=25)]
    yield 'object',[dict(op=DISPLACE,mapPath='map.png'),dict(op=detail.EDIT,params=dict(mapDocument=0))]
    for first in (dict(op=SHEAR,amount=-53),dict(op=ZIG,amount=73,ridges=9),
                  dict(op=DISPLACE,mapPath='map.png',horizontal=30,vertical=-20)):
        for src in ('wide','masked','inset'):
            yield src,[first]
        yield 'pixels',[dict(op='select_rect',x0=13,y0=9,x1=50,y1=36),first]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for replace in (True,False):
            params = dict(horizontal=55,fit='tile') if first['op'] == DISPLACE else dict(amount=36)
            yield 'object',[first,dict(op=detail.EDIT,params=params,replace=replace)]
    yield 'object',[dict(op=DISPLACE,mapPath='map.png'),
                    dict(op=detail.EDIT,replace=True,params=dict(mapPath='map.png',vertical=32))]
    yield 'object',[dict(op=ZIG),dict(op=SHEAR,amount=25),dict(op='filter.blur.boxBlur',radius=2)]


def prepare(folder):
    inset(folder)
    image = Image.new('RGBA',(17,11))
    for y in range(11):
        for x in range(17):
            image.putpixel((x,y),((127+x*13)%256,(128+y*19)%256,0,(x*y*11)%256 if x>8 else 255))
    image.save(folder/'map.png')


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=SHEAR,amount=-101),dict(op=ZIG,ridges=21),dict(op=ZIG,style='bad'),
               dict(op=DISPLACE),dict(op=DISPLACE,horizontal=1000)]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png')})
    for i,(src,steps) in enumerate(jobs()):
        if src == 'pixels':
            continue
        data = (folder/f'{i}.psd').read_bytes()
        if steps[0]['op'] == DISPLACE:
            if steps[-1].get('replace') and 'mapPath' not in steps[-1]['params']:
                assert b'noDisplacementMap' in data and b'DspD' not in data
            else:
                assert b'DspD' in data and b'map.png' not in data
        if any(step['op'] == SHEAR for step in steps):
            assert b'openShopFiltersV1' in data


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
