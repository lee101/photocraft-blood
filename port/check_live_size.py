"""Resize live shapes and fill layers; reopen and re-edit both PSD exports."""
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import binary, oracle
from check_paint import solid, recolor, gradient, edit
from check_shape import gradient as ramp


def run(folder,commands):
    job = dict(width=128,height=96,background=0,commands=commands)
    (folder/'live.json').write_text(json.dumps(job))
    subprocess.run([binary,'--script','live.json'],cwd=folder,check=True)


def sources():
    move = dict(op='shape.edit',move=[3,-2],stroke=dict(width=4.25))
    face = dict(op='shape.create',kind='rect',name='Copper',rect=[14.25,21,91,58.5],fill='#e25725')
    line = dict(width=5.5,color='#1247a6',align='outside')
    tile = dict(pattern='Twill',scale=75)
    for kind in ('rect','ellipse','triangle','polygon','star'):
        yield [dict(face,kind=kind)],move
    for opts in (dict(kind='roundedRect',radii=[3,12,17,2]),
                 dict(kind='polygon',sides=7,cornerRadius=4,stroke=line),
                 dict(kind='line',to=[111,18],weight=5,**{'from':[12,70]}),
                 dict(kind='line',to=[111,18],weight=5,arrowEnd=True,**{'from':[12,70]}),
                 dict(kind='ellipse',stroke=dict(line,dashes=[2,1],cap='round')),
                 dict(kind='triangle',fill=None,stroke=dict(line,align='center')),
                 dict(fill=ramp('linear',angle=33)),
                 dict(kind='ellipse',fill=ramp('radial',angle=-72),stroke=dict(width=5,fill=ramp('linear',angle=48))),
                 dict(fill=tile),dict(kind='ellipse',fill=tile,stroke=dict(width=6,fill=tile)),
                 dict(kind='rect',stroke=line,useAlignedRendering=True)):
        prep = [dict(op='open',path='tiles.psd')] if opts.get('fill') == tile else []
        # Without a stroke PhotoCraft reopens its own patterned shape as
        # a vector-masked fill. A layer style remains editable on both.
        change = dict(op='layer.layerStyle.colorOverlay',opacity=35) if prep and 'stroke' not in opts else move
        yield [*prep,dict(face,**opts)],change
    yield [solid],recolor
    for style in ('linear','radial','angle','reflected','diamond'):
        yield [dict(gradient,style=style,angle=32,offset=[10,-15],scale=80)],edit
    for scale in (1,73,100,900):
        yield [dict(op='layer.newFillLayer.pattern',pattern='Dots',scale=scale,phase=[2.25,-3.75],angle=33)],dict(
            op='layer.fill.pattern.set',angle=-90,link=False)


def cases():
    for ops,change in sources():
        for w,h in ((192,144),(64,48),(113,57),(172,121)):
            yield [*ops,dict(op='image.imageSize',width=w,height=h,scaleStyles=False)],change
        for w,h in ((147,109),(95,71)):
            yield [*ops,dict(op='image.canvasSize',width=w,height=h,anchor='bottomRight')],change
    for name,change in [('ramp',edit),('tile',dict(op='layer.fill.pattern.set',angle=-25))]:
        start = dict(op='open',path=name+'-cache.psd')
        for w,h in ((192,144),(64,48),(178,133),(113,57),(172,121)):
            for method in ('nearest','bicubic','lanczos'):
                yield [start,dict(op='image.imageSize',width=w,height=h,resample=method)],change
        for w,h in ((147,109),(95,71)):
            yield [start,dict(op='image.canvasSize',width=w,height=h,anchor='bottomRight')],change


def fixture(folder):
    tile = Image.new('RGBA',(128,96))
    for y in range(9):
        for x in range(13):
            tile.putpixel((x,y),(20*x,29*y,(x*71+y*23)%256,(x*93+y*37)%256))
    tile.save(folder/'tile.png')
    run(folder,[dict(op='load',path='tile.png'),dict(op='select_rect',x0=0,y0=0,x1=12,y1=8),
                dict(op='export_pat',name='Twill',path='tile.pat')])
    jobs = list(cases())
    (folder/'ops.json').write_text(json.dumps(jobs))
    run(folder,[dict(op='save',path='input.psd')])
    run(folder,[dict(op='pattern.import',path='tile.pat'),dict(op='save',path='tiles.psd')])
    for name,command,key in [('ramp',dict(gradient,angle=22),b'GdFl'),
                             ('tile',dict(op='layer.newFillLayer.pattern',pattern='Dots',scale=72,
                                          phase=[2.25,-3.75]),b'PtFl')]:
        run(folder,[command,dict(op='save',path='seed.psd')])
        doc = PSDImage.open(folder/'seed.psd')
        # Keep deliberately different stored pixels to distinguish model
        # evaluation from resampling the author's cached fill.
        doc[-1].tagged_blocks.get_data(key)[b'Scl '].value = 135
        doc.save(folder/f'{name}-cache.psd')
    for i,(steps,_) in enumerate(jobs):
        prep = [] if steps[0]['op'] == 'open' else [dict(op='open',path='input.psd')]
        run(folder,[*prep,*steps,
                    dict(op='save',path=f'{i}.png'),dict(op='save',path=f'{i}.psd')])


def geometry(path):
    doc = PSDImage.open(path)
    layer = doc[-1]
    blocks = layer.tagged_blocks
    def paint(p):
        if p is None:
            return None
        values = [p[key].value if key in p else default for key,default in
                  [(b'Angl',0),(b'Scl ',100),(b'Algn',True)]]
        if b'phase' in p:
            values.extend(p[b'phase'][k].value for k in (b'Hrzn',b'Vrtc'))
        return tuple(round(float(v),4) for v in values)
    stroke = blocks.get_data(b'vstk')
    outline = None
    if stroke and stroke[b'strokeEnabled'].value:
        outline = (stroke[b'strokeStyleLineWidth'].value,paint(stroke[b'strokeStyleContent']))
    paths = []
    if layer.has_vector_mask():
        for sub in layer.vector_mask.paths:
            paths.append([(pt.anchor,pt.preceding,pt.leaving) for pt in sub])
    return doc.size,layer.kind,paths,outline,paint(blocks.get_data(b'PtFl')),paint(blocks.get_data(b'GdFl'))


def compare(folder):
    failures = []
    exact = 0
    def check(name,target):
        nonlocal exact
        actual = Image.open(folder/f'{name}.png').convert('RGBA').convert('RGBa')
        ref = Image.frombytes('RGBa',actual.size,(folder/f'{target}.rgba').read_bytes())
        error = max(v for _,v in ImageChops.difference(ref,actual).getextrema())
        if error > 1:
            failures.append((name,target,error))
        exact += error == 0
    jobs = list(cases())
    for i,(steps,change) in enumerate(jobs):
        actual = geometry(folder/f'{i}.psd')
        expected = geometry(folder/f'{i}.ref.psd')
        assert actual == expected,(i,actual,expected)
        check(i,i)
        for src,tag in [(str(i),'cache'),(f'{i}.ref','ref')]:
            name = f'{i}.{tag}'
            run(folder,[dict(op='open',path=src+'.psd'),dict(op='save',path=name+'.png'),
                        change,dict(op='save',path=name+'.edit.png')])
            check(name,name)
            check(name+'.edit',name+'.edit')
            # PhotoCraft reopens its own unstroked pattern as a fill,
            # unlike the shape retained by our explicit stroke descriptor.
            if tag == 'cache' and change['op'] != 'layer.layerStyle.colorOverlay':
                check(name+'.edit',f'{i}.ref.edit')
    count = sum(5 if change['op'] == 'layer.layerStyle.colorOverlay' else 6 for _,change in jobs)
    print(f'{len(jobs)} live size workflows; {exact}/{count} exact renders')
    assert not failures,failures


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'paint','engine-core')
        compare(folder)
