"""Resize embedded sources, then edit through both PSD readers and layered TIFF."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import oracle
from check_layer_warp import run
from check_smart_warp import inputs, cases as warps

EXTRA = {
    'offset': [54.5, 60.5, 182.5, 60.5, 182.5, 156.5, 54.5, 156.5],
    'skew': [38, 42, 184, 76, 173, 191, 27, 157],
    'small': [41, 62, 74, 66, 99, 95, 40, 89],
    'flip': [182, 55, 40, 55, 40, 147, 182, 147],
}


def cases():
    for name in ('plain', 'scaled', 'distorted', *EXTRA, 'shared', 'filtered'):
        for suffix in (('', '-arc', '-mesh') if name in ('plain','scaled','distorted') else ('',)):
            for w,h,method in [(384,384,'nearest'), (128,128,'bicubic'), (197,311,'lanczos')]:
                yield name+suffix, dict(op='image.imageSize',width=w,height=h,resample=method)
            for w,h,anchor in [(291,319,'center'), (145,136,'bottomRight')]:
                yield name+suffix, dict(op='image.canvasSize',width=w,height=h,anchor=anchor)


def prepare(folder, reuse_inputs=False):
    inputs(folder,reuse_inputs)
    if not reuse_inputs:
        run(folder,[dict(op='open',path='plain.psd'),dict(op='smart.duplicate'),
                    dict(op='smart.transform',quad=[12,15,80,15,80,75,12,75]),
                    dict(op='save',path='shared.psd')])
    run(folder,[dict(op='open',path='plain.psd'),dict(op='select_rect',x0=88,y0=96,x1=134,y1=170),
                dict(op='filter',value=1),dict(op='save',path='filtered.psd')])
    for name,quad in EXTRA.items():
        run(folder,[dict(op='open',path='plain.psd'),dict(op='smart.transform',quad=quad),
                    dict(op='save',path=name+'.psd')])
    for name in ('plain','scaled','distorted'):
        changes = [op for n,op in warps() if n == name]
        for suffix,change in [('-arc',changes[0]),('-mesh',changes[-1])]:
            run(folder,[dict(op='open',path=name+'.psd'),change,
                        dict(op='save',path=name+suffix+'.psd')])


def fixture(folder, reuse_inputs=False):
    prepare(folder, reuse_inputs)
    jobs = list(cases())
    (folder/'cases.json').write_text(json.dumps(jobs))
    reports = []
    for i,(name,cmd) in enumerate(jobs):
        replies = run(folder,[dict(op='open',path=name+'.psd'),cmd,
                              dict(op='save',path=f'{i}.live.png'),dict(op='save',path=f'{i}.psd')])
        reports.append(replies[-1])
    (folder/'reports.json').write_text(json.dumps(reports))


def compare(folder):
    errors = []
    exact = 0
    reports = json.loads((folder/'reports.json').read_text())
    for i,(name,cmd) in enumerate(cases()):
        expected = json.loads((folder/f'{i}.reply').read_text())
        assert reports[i] == expected,(i,reports[i],expected)
        size = (cmd['width'],cmd['height'])
        placements = []
        for tag in ('', '.ref'):
            filename = f'{i}{tag}.psd'
            doc = PSDImage.open(folder/filename)
            assert doc.size == size
            obj = doc[-1].smart_object
            assert obj.data == (folder/'ink.png').read_bytes(),filename
            if name == 'shared':
                assert doc[-2].smart_object.unique_id == obj.unique_id
            blocks = doc[-1].tagged_blocks.get_data(b'SoLd').data
            placements.append((*obj.transform_box, *map(float, blocks[b'Trnf']),
                               *map(float, blocks[b'nonAffineTransform'])))
            run(folder,[dict(op='open',path=filename),dict(op='save',path=f'{i}{tag}.open.png'),
                        dict(op='save',path='exchange.tif',tiff_layers=True,tiff_zip=True),
                        dict(op='open',path='exchange.tif'),dict(op='smart.replace',path='new.png'),
                        dict(op='save',path=f'{i}{tag}.new.png')])
        assert max(abs(x-y) for x,y in zip(*placements, strict=True)) < 1e-8,(i,placements)
        for tag in ('live','cache','open','ref.open','new','ref.new','blood'):
            target = 'new' if tag in ('new','ref.new','blood') else 'live'
            expected = (folder/f'{i}.{target}.rgba').read_bytes()
            if tag in ('cache','blood'):
                data = (folder/f'{i}.{tag}.rgba').read_bytes()
            else:
                with Image.open(folder/f'{i}.{tag}.png') as img:
                    assert img.size == size
                    data = img.convert('RGBa').tobytes()
            assert len(data) == len(expected) == size[0]*size[1]*4
            diff = ImageChops.difference(Image.frombytes('RGBA',size,data),
                                         Image.frombytes('RGBA',size,expected))
            peak = max(hi for _,hi in diff.getextrema())
            if peak > 1:
                errors.append((i,tag,peak,sum(v>1 for v in diff.tobytes())))
            exact += peak == 0
    print(f'{len(reports)} smart size workflows; {exact}/{7*len(reports)} exact renders')
    assert not errors,errors


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'smart_warp','engine-core')
        compare(folder)
