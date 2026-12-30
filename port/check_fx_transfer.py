"""Compare Smart Filter drag/copy against pinned PhotoCraft and both PSD readers."""
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import binary, oracle

TRANSFER = 'layer.smartFilter.transfer'
SIZE = (64,48)
BLURS = {f'{kind}-{r}':(kind,r) for kind in (2,3) for r in (1,2,4,5,9,64)}
SOURCES = ('bare','masked','both','disabled','hidden','blended','shared',*BLURS)


def run(folder,steps,fail=False,size=SIZE):
    job = dict(width=size[0],height=size[1],background=0,commands=steps)
    (folder/'job.json').write_text(json.dumps(job))
    proc = subprocess.run([binary,'--script','job.json'],cwd=folder,text=True,capture_output=True)
    if fail:
        assert proc.returncode != 0 and 'script error:' in proc.stderr,(steps,proc)
        return
    assert proc.returncode == 0,(steps,proc.stderr)
    return [json.loads(s) for s in proc.stdout.splitlines() if s.startswith('{')]


def inputs(folder):
    for n in (1,2):
        im = Image.new('RGBA',(28,32))
        for y in range(32):
            for x in range(28):
                im.putpixel((x,y),((x*17+n)%256,(y*11+n)%256,(x*y+n)%256,32+(x*5+y*7)%224))
        im.save(folder/f'ink{n}.png')
    for name in SOURCES:
        cmd = [dict(op='smart.place',path='ink2.png',quad=[2,8,30,8,30,40,2,40])]
        if name == 'shared':
            cmd += [dict(op='smart.duplicate'),dict(op='smart.transform',quad=[34,8,62,8,62,40,34,40])]
        else:
            cmd += [dict(op='smart.place',path='ink1.png',quad=[34,8,62,8,62,40,34,40])]
        if name != 'bare':
            cmd.append(dict(op='select_rect',x0=8,y0=5,x1=49,y1=28))
        kind,radius = BLURS.get(name,(16,1))
        cmd += [dict(op='filter',value=1),dict(op='filter',value=kind,radius=radius),dict(op='deselect')]
        if name in BLURS and radius in (2,9):
            cmd.append(dict(op='layer.smartFilter.setParams',index=1,opacity=65,blend=2))
        if name == 'disabled':
            cmd.append(dict(op='layer.smartFilter.maskEnabled',value=0))
        if name == 'hidden':
            cmd.append(dict(op='layer.smartFilter.visibility',index=1,value=0))
        if name == 'blended':
            cmd.append(dict(op='layer.smartFilter.setParams',index=0,opacity=65,blend=2))
        if name in ('both','hidden','blended','shared'):
            cmd.append(dict(op='select_layer',value=1))
            if name == 'both':
                cmd.append(dict(op='select_rect',x0=2,y0=15,x1=40,y1=38))
            cmd.append(dict(op='filter',value=1))
        run(folder,cmd+[dict(op='save',path=name+'.psd')])


def jobs():
    for src in SOURCES:
        for copy in (True,False):
            for index in (None,0,1):
                cmd = {'from':1,'to':2,'copy':copy}
                if index is not None:
                    cmd['filter'] = index
                yield src,cmd
            if src in ('both','hidden','blended','shared'):
                yield src,{'from':2,'to':1,'filter':0,'copy':copy}
    for src in ('both','3-5','2-9'):
        for action,opts in [('move',dict(to=0)),('delete',{}),('setVisible',{}),
                            ('setVisible',dict(index=0,visible=False)),
                            ('disableSmartFilters',{}),('disableFilterMask',{}),
                            ('deleteFilterMask',{}),('clearSmartFilters',{})]:
            yield src,dict(op='layer.smartFilter.'+action,layer=1,**opts)
        for blend in ('normal','multiply','Screen','soft-light','Color Dodge','linearDodgeAdd'):
            yield src,dict(op='layer.smartFilter.blendingOptions',layer=1,blend=blend,opacity=.625)
    yield 'both',dict(op='layer.smartFilter.blendingOptions',layer=2,blend='overlay',opacity=42.25)


def fixture(folder,reuse_inputs=False):
    if not reuse_inputs:
        inputs(folder)
    (folder/'cases.json').write_text(json.dumps(list(jobs())))
    for i,(src,cmd) in enumerate(jobs()):
        replies = run(folder,[dict(op='open',path=src+'.psd'),{'op':TRANSFER,**cmd},
                              dict(op='save',path=f'{i}.live.png'),dict(op='save',path=f'{i}.psd')])
        expected = {'layer':cmd['layer']} if 'op' in cmd else {'from':cmd['from'],'to':cmd['to']}
        assert replies[-1] == expected
    for extra in ({'index':0},{'index':None},{'filter':-1},{'filter':3},{'filter':'all'},
                  {'to':1},{'to':3},{'from':99},{'from':2,'to':1}):
        run(folder,[dict(op='open',path='bare.psd'),{'op':TRANSFER,'from':1,'to':2,**extra}],True)


def compare(folder):
    errors = []
    exact = 0
    for i,(src,cmd) in enumerate(jobs()):
        def check(tag):
            nonlocal exact
            target = Image.frombytes('RGBa',SIZE,(folder/f'{i}.{tag}.rgba').read_bytes())
            with Image.open(folder/f'{i}.{tag}.png') as im:
                assert im.size == SIZE
                diff = ImageChops.difference(im.convert('RGBa'),target)
            peak = max(hi for _,hi in diff.getextrema())
            exact += peak == 0
            if peak > 1:
                errors.append((i,src,tag,peak))
        check('live')
        for suffix,prefix in (('',''),('.ref','ref.')):
            path = f'{i}{suffix}.psd'
            psd = PSDImage.open(folder/path)
            for layer in (1,2):
                n = 2 if src == 'shared' else 3-layer
                assert psd[layer].smart_object.data == (folder/f'ink{n}.png').read_bytes()
            run(folder,[dict(op='open',path=path),dict(op='save',path=f'{i}{suffix}.cache.png'),
                        *[dict(op='layer.smartObjects.setInterpolation',layer=k,interpolation='bicubic')
                          for k in (1,2)],dict(op='save',path=f'{i}{suffix}.edit.png')])
            check(prefix+'cache')
            check(prefix+'edit')
    print(f'{len(list(jobs()))} Smart Filter workflows; {exact}/{5*len(list(jobs()))} exact')
    assert not errors,errors


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
