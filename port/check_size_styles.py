"""Compare Image Size layer styles, mask feathering and PSD exchange with PhotoCraft."""
import json
import tempfile
from pathlib import Path
from struct import pack

from PIL import Image, ImageChops
from psd_tools import PSDImage
from psd_tools.constants import Tag

from check_fill import run
from check_fx import oracle
from check_press_layers import W, H, psd


def cases():
    def fx(kind, **params):
        return dict(op='layer.layerStyle.'+kind, **params)
    shadow = fx('dropShadow',distance=7.5,size=4.25)
    edge = fx('stroke',size=3,position='outside')
    pat = fx('patternOverlay',pattern='Dots',scale=75)
    toggle = dict(op='layer.setEffectsVisible')
    vector = dict(op='layer.vectorMask.add',path=dict(subpaths=[
        dict(knots=[[5,8],[47,8],[47,42],[5,42]])]))
    groups = [
        [shadow], [fx('innerShadow',distance=4,size=3)],
        [fx('innerGlow',size=7)], [fx('outerGlow',size=8)],
        [fx('satin',size=8,distance=4)], [edge],
        [fx('bevelEmboss',size=5,soften=2)],
        [fx('bevelEmboss',size=4,soften=1,texture='Bricks',textureScale=150)],
        [dict(edge,fillType='pattern',pattern='Weave',patternScale=65)],
        [pat], [dict(pat,scale=1)], [dict(pat,scale=900)],
        [fx('gradientOverlay',scale=83)], [fx('colorOverlay',color='#8840ca')],
        [shadow,dict(shadow,add=True,distance=2,angle=-60),edge],
        [shadow,toggle], [shadow,edge,dict(toggle,index=0)],
        [vector,dict(op='layer.vectorMask.edit',feather=2.5),shadow],
        [dict(op='layer.layerMask.edit',feather=1.5),edge],
    ]
    for group in groups:
        source = 'masked' if group[-1] == edge and 'feather' in group[0] else 'input'
        start = dict(op='open',path=source+'.psd')
        for w,h in ((146,102),(44,28),(98,69),(113,31)):
            for scale in (True,False):
                size = dict(op='image.imageSize',width=w,height=h)
                if not scale:
                    size['scaleStyles'] = False
                yield [start,*group,size],toggle
        yield [start,*group,dict(op='image.canvasSize',width=94,height=67,anchor='bottomRight')],toggle
        yield [start,*group,dict(op='image.imageSize',percent=125),
               dict(op='image.imageSize',percent=60,scaleStyles=False)],toggle
        for pct in (1,50,100,115.5,200,333):
            yield [start,*group,fx('scaleEffects',scale=pct)],toggle
    start = dict(op='open',path='input.psd')
    for effect in (dict(shadow,size=135,distance=16000),fx('bevelEmboss',size=5,soften=12)):
        yield [start,effect,dict(op='image.imageSize',percent=200)],toggle


def fixture(folder):
    def patch(i,c):
        return bytes((255 if c == -1 else (x*17+y*31+c*93)%256)
                     if 12<=x<61 and 10<=y<42 else 0 for y in range(H) for x in range(W))
    mask = pack('>4iBBxx',0,0,H,W,255,0),bytes(255 if x<42 else 0 for y in range(H) for x in range(W))
    for name,masks in [('input',None),('masked',{0:mask})]:
        path = folder/f'{name}.psd'
        path.write_bytes(psd([(b'norm',255,True,True)],masks,colors=3,pattern=patch))
        image = PSDImage.open(path)
        image[-1].tagged_blocks.set_data(Tag.REFERENCE_POINT,[12.75,-13.25])
        image.save(path)
    jobs = list(cases())
    (folder/'ops.json').write_text(json.dumps(jobs))
    for i,(ops,_) in enumerate(jobs):
        run(folder,ops+[dict(op='save',path=f'{i}.{ext}') for ext in ('png','psd')])


def geometry(path):
    layer = PSDImage.open(path)[-1]
    tags = layer.tagged_blocks
    data = layer._record.mask_data
    params = data.parameters if data else None
    feathers = (params.user_mask_feather,params.vector_mask_feather) if params else None
    effects = tags.get_data(b'lfx2')
    settings = {}
    for kind,entries in effects.items():
        if kind in (b'masterFXSwitch',b'Scl '):
            continue
        for index,effect in enumerate(entries if kind.endswith(b'Multi') else [entries]):
            keys = (b'enab',b'Dstn',b'blur',b'Sz  ',b'Sftn',b'Scl ')
            settings[kind,index] = {key:effect[key].value for key in keys if key in effect}
    return (tuple(tags.get_data(Tag.REFERENCE_POINT)),feathers,
            effects[b'masterFXSwitch'].value,settings)


def compare(folder):
    failures = []
    largest = 0
    exact = 0
    def check(name,target):
        nonlocal largest,exact
        actual = Image.open(folder/f'{name}.png').convert('RGBA').convert('RGBa')
        ref = Image.frombytes('RGBa',actual.size,(folder/f'{target}.rgba').read_bytes())
        error = max(v for _,v in ImageChops.difference(ref,actual).getextrema())
        if error > 1:
            failures.append((name,target,error))
        largest = max(largest,error)
        exact += error == 0
    jobs = list(cases())
    for i,(ops,edit) in enumerate(jobs):
        actual = geometry(folder/f'{i}.psd')
        expected = geometry(folder/f'{i}.ref.psd')
        assert actual == expected,(i,actual,expected)
        check(i,i)
        for src,tag in [(str(i),'cache'),(f'{i}.ref','ref')]:
            name = f'{i}.{tag}'
            run(folder,[dict(op='open',path=src+'.psd'),dict(op='save',path=name+'.png'),
                        edit,dict(op='save',path='edit.tif',tiff_layers=True,tiff_zip=True),
                        dict(op='open',path='edit.tif'),dict(op='save',path=name+'.edit.png')])
            check(name,name)
            check(name+'.edit',name+'.edit')
            if tag == 'cache':
                check(name,f'{i}.ref')
    print(f'{len(jobs)} style workflows, {exact}/{6*len(jobs)} exact renders, largest difference {largest}')
    assert not failures,failures


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'overlay','engine-core')
        compare(folder)
