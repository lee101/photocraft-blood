"""Check sampler choices and distinguish live rendering from PSD cache retention."""
import json
import tempfile
from pathlib import Path

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import oracle
from check_layer_warp import run
from check_smart_size import EXTRA, prepare

SET = 'layer.smartObjects.setInterpolation'


def cases():
    for name in ('plain', 'scaled', 'distorted', *EXTRA, 'shared', 'filtered',
                 'scaled-arc', 'distorted-mesh'):
        for method in ('nearest', 'bilinear', 'bicubic', 'nearestNeighbor'):
            cmd = dict(op=SET, interpolation=method)
            yield name, cmd, []
            yield name, cmd, [dict(op='image.imageSize', width=197, height=311)]
            yield name, cmd, [dict(op='image.canvasSize', width=175, height=159, anchor='right')]


def fixture(folder, reuse_inputs=False):
    prepare(folder, reuse_inputs)
    run_jobs(folder,list(cases()),'interpolation')


def run_jobs(folder,jobs,key):
    (folder/'cases.json').write_text(json.dumps([(name,dict(c,after=after)) for name,c,after in jobs]))
    reports = []
    for i,(name,cmd,after) in enumerate(jobs):
        cmd = cmd.copy()
        before = cmd.pop('before',[])
        result = run(folder,[dict(op='open',path=name+'.psd'),*before,cmd,*after,
                             dict(op='save',path=f'{i}.live.png'),dict(op='save',path=f'{i}.psd'),
                             dict(op='smart.replace',path='new.png'),dict(op='save',path=f'{i}.new.png')])
        reply = next(v for v in result if key in v)
        # PSD import assigns OpenShop node ids from the top down.
        assert reply.pop('layer') == 1, (name,reply)
        reports.append(reply)
    (folder/'reports.json').write_text(json.dumps(reports))


def compare(folder):
    compare_jobs(folder,list(cases()),'interpolation')


def compare_jobs(folder,jobs,label,verify=None):
    errors = []
    reports = json.loads((folder/'reports.json').read_text())
    exact = 0
    reset = 0
    drift = []
    for i,(name,cmd,after) in enumerate(jobs):
        expected = json.loads((folder/f'{i}.reply').read_text())
        if verify:
            verify(folder,i,reports[i],expected)
        else:
            assert reports[i] == expected
        size = (after[0]['width'],after[0]['height']) if after else (256,256)
        def check(label,ref):
            nonlocal exact
            target = (folder/f'{i}.{ref}.rgba').read_bytes()
            with Image.open(folder/f'{i}.{label}.png') as image:
                assert image.size == size and len(target) == 4*size[0]*size[1]
                diff = ImageChops.difference(image.convert('RGBa'), Image.frombytes('RGBa',size,target))
            peak = max(hi for _,hi in diff.getextrema())
            if peak > 1:
                errors.append((i,name,cmd.get('interpolation',cmd.get('before')),label,peak,diff.getbbox()))
            exact += peak == 0
        check('live','live')
        check('new','new')
        for suffix,prefix,edit in [('', '', 'blood'),('.ref','ref.','ref.new')]:
            file = f'{i}{suffix}.psd'
            obj = PSDImage.open(folder/file)[-1].smart_object
            assert obj.data == (folder/'ink.png').read_bytes()
            run(folder,[dict(op='open',path=file),dict(op='save',path=f'{i}{suffix}.open.png'),
                        dict(op='smart.replace',path='new.png'),dict(op='save',path=f'{i}{suffix}.edit.png')])
            check(prefix+'open',prefix+'cache')
            if not verify:
                check(prefix+'open','live')
            check(prefix+'edit',edit)
        if verify:
            # Compare both writers against the reference writer. In some cases
            # PhotoCraft's own PSD reopens differently from its live preview.
            check('open','ref.cache')
            check('edit','ref.new')
            a,b = [Image.frombytes('RGBa',size,(folder/f'{i}.{t}.rgba').read_bytes())
                   for t in ('live','ref.cache')]
            peak = max(v for _,v in ImageChops.difference(a,b).getextrema())
            if peak > 1:
                drift.append((name,cmd['before'],peak))
        reset += (folder/f'{i}.new.rgba').read_bytes() != (folder/f'{i}.ref.new.rgba').read_bytes()
    print(f'{len(reports)} Smart {label} workflows, {exact}/{8*len(reports)} exact, '
          f'{reset} upstream replacements differ after PSD reopening')
    assert not errors,errors
    return drift


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'smart_warp','engine-core')
        compare(folder)
