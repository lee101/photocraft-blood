"""Lighting Effects RGB8, including multi-light stacks and private PSD replay."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture
from check_fx_oil import CROSS, prepare

OP = 'filter.render.lightingEffects'
LAMPS = [dict(kind='spot',x=.2,y=.8,z=.3,targetX=.75,targetY=.32,hotspot=32,
              cone=51,color=[.9,.25,.75],intensity=48),
         dict(kind='infinite',angle=75,elevation=57,color=[.1,.6,.9],intensity=31),
         dict(kind='point',x=.66,y=.27,radius=.52,intensity=-27)]


def jobs():
    settings = [dict(op=OP),dict(op=OP,lightType='point',color='#cc1155'),
                dict(op=OP,lightType='infinite',angle=-180,elevation=90,gloss=-100,exposure=-100),
                dict(op=OP,lightX=1,lightY=0,lightZ=2,targetX=0,targetY=1,cone=89,hotspot=100),
                dict(op=OP,lightType='point',lightZ=0,radius=.01,ambience=100),
                dict(op=OP,lightType='infinite',angle=-27.5,elevation=0,texture='green',height=100),
                dict(op=OP,texture='alpha',whiteIsHigh=False,color=[.18,.7,1,.3],gloss=100),
                dict(op=OP,texture='red',metallic=-100,gloss=25.5,exposure=23.25,height=74),
                dict(op=OP,texture='luminance',intensity=-73,ambience=78,metallic=100),
                dict(op=OP,lights=LAMPS,texture='blue',height=85,whiteIsHigh=False),
                dict(op=OP,lights=LAMPS[:2],texture='luminance',exposure=-25,gloss=40),
                dict(op=OP,lights=[],lightType='infinite',exposure=100,ambience=-90),
                dict(op=OP,lights=[dict(kind='bad'),dict(kind='point'),{}],texture='alpha'),
                dict(op=OP,cone=1,hotspot=0,height=0,texture='green',ambience=-100),
                dict(op=OP,lights=[LAMPS[1],dict(kind='infinite',angle=-53.5,elevation=18.75,
                     intensity=47,color=[.87,.15,.23])],texture='red',height=0,metallic=24,gloss=38.5)]
    for step in settings:
        for src in ('pixels','object','masked','wide','inset'):
            yield src,[step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        for x,y in ((54,36),(9,7)):
            yield 'pixels',[dict(op='select_rect',x0=9,y0=7,x1=x,y1=y),step]
    for step in (settings[0],settings[1],settings[6],settings[9],settings[10]):
        yield 'cross',[step]
        yield 'inset',[dict(op='filter.blur.boxBlur',radius=3),step]
    for replace in (False,True):
        for first,patch in [(settings[1],dict(lightX=.35)),(settings[3],dict(lights=LAMPS)),
                            (settings[9],dict(gloss=37.25)),(settings[10],dict(lights=[],lightType='point'))]:
            yield 'object',[first,dict(op=detail.EDIT,replace=replace,params=patch)]
    for src in ('pixels','object'):
        yield src,[settings[0],settings[9]]
        yield src,[dict(op='filter.stylize.solarize'),settings[6]]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [dict(op=OP,**{k:v}) for k,v in [('lightType','other'),('texture','invalid'),
               ('gloss',101),('ambience',-101),('lightX',-1),('lightZ',3),('cone',0),
               ('radius',0),('exposure',101),('hotspot',101),('intensity',101),('height',-1)]]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'inset':(detail.SIZE,'inset.png'),
                   'cross':(CROSS,'cross.png')},raster=('pixels','cross'),retained=lambda steps: True)
    for i,(src,_) in enumerate(jobs()):
        if src not in ('pixels','cross'):
            assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes(),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
