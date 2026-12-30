"""Run the same detail filters against PhotoCraft and Blood on real PSD documents."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import oracle
from check_fx_transfer import SIZE, run

MOTION = 'filter.blur.motionBlur'
UNSHARP = 'filter.sharpen.unsharpMask'
SMART = 'filter.sharpen.smartSharpen'
HIGH = 'filter.other.highPass'
EDIT = 'layer.smartFilter.setParams'


def settings():
    yield dict(op='filter.sharpen.sharpen')
    yield dict(op='filter.sharpen.sharpenMore')
    yield dict(op=SMART)
    for r in (.1,.45,1,1.5,2.75,5,13.5,32,64):
        for amount,noise in [(1,0),(100,10),(237.5,42.25),(500,100)]:
            yield dict(op=SMART,radius=r,amount=amount,reduceNoise=noise)
    for distance,angle in [(1,0),(2,90),(3,45),(8,-30),(15.5,67),(34,180),(64,30),
                           (78,-123),(200,25),(512,-70),(63,0),(256,0),(2000,0)]:
        yield dict(op=MOTION,distance=distance,angle=angle)
    for r in (.1,.2,.45,.7,1,1.5,2,2.5,2.75,3,5,15,64,83.75,1000):
        yield dict(op=HIGH,radius=r)
    for r,amount,threshold in [(.1,50,0),(.5,60,0),(1,125,2),(1.5,400,8),
                               (3,75.5,12),(12,275,85),(64,500,0),(5,250,255)]:
        yield dict(op=UNSHARP,radius=r,amount=amount,threshold=threshold)


def jobs():
    for step in settings():
        for file in ('object','pixels'):
            yield file,[step]
    for first,patch in [(dict(op=MOTION,distance=6,angle=15),dict(angle=-42,distance=20)),
                        (dict(op=SMART,radius=2.5,amount=145,reduceNoise=35),dict(reduceNoise=85.5)),
                        (dict(op=HIGH,radius=10),dict(radius=1.5)),
                        (dict(op=UNSHARP,radius=1,amount=70,threshold=5),dict(threshold=17,radius=2.25))]:
        yield 'object',[first,dict(op=EDIT,params=patch)]
        yield 'object',[first,dict(op=EDIT,replace=True,params={k:v for k,v in (first|patch).items() if k != 'op'})]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
        yield 'masked',[first]
    initial = dict(op=SMART,radius=1.75,amount=275,reduceNoise=90)
    yield 'object',[initial,dict(op=EDIT,replace=True,params=dict(amount=200))]
    yield 'object',[initial,dict(op=EDIT,params=dict(radius=2.25,amount=82.5))]


def fixture(folder,reuse_inputs=False,jobs=jobs,invalid=None,prepare=None,psd_only=()):
    if not reuse_inputs:
        image = Image.new('RGBA',SIZE)
        for y in range(48):
            for x in range(64):
                a = 0 if (x-22)**2+(y-34)**2 < 80 else 1+(x*9+y*7)%255
                image.putpixel((x,y),((x*17+y)%256,(y*11+x)%256,(x*y+25)%256,a))
        image.save(folder/'detail.png')
        run(folder,[dict(op='open',path='detail.png'),dict(op='save',path='pixels.psd')])
        run(folder,[dict(op='smart.place',path='detail.png',quad=[0,0,64,0,64,48,0,48]),
                    dict(op='save',path='object.psd'),dict(op='select_rect',x0=9,y0=6,x1=44,y1=38),
                    dict(op='filter',value=1),dict(op='save',path='masked.psd')])
        if prepare:
            prepare(folder)
    if invalid is None:
        invalid = [dict(op=SMART,**{key:value}) for key,lo,hi in
                   [('reduceNoise',-1,101),('radius',0,65),('amount',0,501)] for value in (lo,hi)]
    (folder/'invalid.json').write_text(json.dumps(invalid))
    for step in invalid:
        run(folder,[dict(op='open',path='object.psd'),step],fail=True)
    (folder/'cases.json').write_text(json.dumps([(src,dict(steps=steps)) for src,steps in jobs()]))
    for i,(src,steps) in enumerate(jobs()):
        commands = [dict(op='open',path=src+'.psd'),*steps,dict(op='save',path=f'{i}.live.png'),
                    dict(op='save',path=f'{i}.psd')]
        if src not in psd_only:
            commands.append(dict(op='save',path=f'{i}.tif',tiff_layers=True,tiff_zip=True))
        replies = run(folder,commands)
        assert len(replies) == sum(step['op'] not in ('select_rect','select.rect') for step in steps)
        for reply in replies:
            if steps == [dict(op="filter.filterGallery",list=True)]:
                assert "layer" not in reply
                continue
            assert reply.pop('layer') == 1,(i,reply)
        (folder/f'{i}.actual').write_text(json.dumps(replies))


def compare(folder,jobs=jobs,images=None,raster=('pixels',),psd_only=(),retained=None,strict=False):
    exact = 0
    checked = 0
    errors = []
    for i,(src,steps) in enumerate(jobs()):
        size,source = (images or {}).get(src,(SIZE,'detail.png'))
        expected = json.loads((folder/f'{i}.reply').read_text())
        actual = json.loads((folder/f'{i}.actual').read_text())
        assert actual == expected,(i,actual,expected)
        def check(tag):
            nonlocal exact,checked
            reference = tag.removeprefix('tiff.')
            # Some settings have no PSD representation. The reference oracle
            # renders the live settings before its exporter drops the stage.
            if reference == 'edit' and retained and retained(steps):
                reference = 'retained'
            # PhotoCraft omits Shear, Shape, Lens and Gallery blurs on PSD export. For OpenShop's
            # retained stages compare edits to the still-live engine instead.
            if reference == 'edit' and any(s['op'] in ('filter.distort.shear','filter.blur.shapeBlur','filter.blur.lensBlur')
                                           or s['op'].startswith('filter.blurGallery.') for s in steps):
                reference = 'retained'
            target = Image.frombytes('RGBa',size,(folder/f'{i}.{reference}.rgba').read_bytes())
            with Image.open(folder/f'{i}.{tag}.png') as im:
                assert im.size == size
                diff = ImageChops.difference(im.convert('RGBa'),target)
            peak = max(hi for _,hi in diff.getextrema())
            if strict or any(step['op'].startswith(('filter.blurGallery.', 'filter.distort.', 'filter.noise.', 'filter.video.', 'filter.pixelate.', 'filter.stylize.', 'filter.render.')) or step['op'] in (SMART,'filter.other.colorToAlpha','filter.other.custom','filter.other.hsbHsl','filter.other.minimum','filter.other.maximum','filter.other.offset','filter.sharpen.sharpenEdges','filter.blur.radialBlur','filter.blur.surfaceBlur',
                                  'filter.blur.gaussianBlur','filter.blur.boxBlur','filter.blur.shapeBlur',
                                  'filter.blur.average','filter.blur.smartBlur','filter.blur.lensBlur',
                                  'filter.blur.blur','filter.blur.blurMore') for step in steps):
                assert peak == 0,(i,src,tag,peak)
            exact += peak == 0
            checked += 1
            if peak > 1:
                errors.append((i,src,tag,peak))
        check('live')
        for suffix in ('','.ref','.tiff'):
            if suffix == '.tiff' and src in psd_only:
                continue
            path = f'{i}.tif' if suffix == '.tiff' else f'{i}{suffix}.psd'
            cmds = [dict(op='open',path=path),dict(op='save',path=f'{i}{suffix}.cache.png')]
            if src not in raster:
                if suffix != '.tiff':
                    assert PSDImage.open(folder/path)[-1].smart_object.data == (folder/source).read_bytes()
                cmds += [dict(op='layer.smartObjects.setInterpolation',interpolation='bicubic'),
                         dict(op='save',path=f'{i}{suffix}.edit.png')]
            run(folder,cmds)
            prefix = suffix.lstrip('.')+'.' if suffix else ''
            check(prefix+'cache')
            if src not in raster:
                check(prefix+'edit')
    print(f'{len(list(jobs()))} detail filter workflows; {exact}/{checked} exact')
    assert not errors,errors


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
