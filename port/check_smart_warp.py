"""Verify Smart Object warps by replacing contents after PSD exchange."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import oracle
from check_layer_warp import run


def cases():
    styles = ('arc arcLower arcUpper arch bulge shellLower shellUpper flag wave '
              'fish rise fisheye inflate squeeze twist').split()
    for n, style in enumerate(styles):
        for source in ('plain', 'scaled', 'distorted'):
            yield source, dict(op='layer.smartObjects.warp', style=style, bend=42 if n % 2 else -36,
                               hDistort=9, vDistort=-8, vertical=n % 3 == 1)
    for source in ('plain', 'scaled', 'distorted'):
        yield source, dict(op='edit.transform.warp', style='cylinder', values=[62, 167, 188, 70, .3, .2, .4])
        for us, xs in [([0, 1], [46, 95, 153, 210]), ([0, .375, 1], [46, 62, 85, 112, 139, 165, 210])]:
            pts = [[x, 65+42*y] for y in range(4) for x in xs]
            pts[1] = [84, 36]
            pts[-2] = [98, 201]
            mesh = dict(us=us, vs=[0, 1], points=pts)
            yield source, dict(op='edit.transform.warp', mesh=mesh)
            yield source, dict(op='layer.smartObjects.warp',
                               warp=dict(style='custom', bounds=[45, 45, 207, 201], mesh=mesh))


def inputs(folder, reuse_inputs=False):
    for file, w, h in [('ink', 128, 96), ('new', 87, 135)]:
        img = Image.new('RGBA', (w, h))
        for y in range(h):
            for x in range(w):
                img.putpixel((x, y), (x*19 % 256, y*23 % 256, (x+y*3) % 256, 38+(x*9+y*3) % 218))
        path = folder/f'{file}.png'
        if reuse_inputs:
            assert Image.open(path).convert('RGBA').tobytes() == img.tobytes()
        else:
            img.save(path)
    for name, q in [('plain', [64, 80, 192, 80, 192, 176, 64, 176]),
                    ('scaled', [38, 55, 218, 55, 218, 191, 38, 191]),
                    ('distorted', [66, 54, 182, 74, 202, 192, 49, 167])]:
        # Place allocates a fresh source ID and placement ID. Start cross-host
        # byte comparisons with the same PSD, not two independent placements.
        if reuse_inputs:
            obj = PSDImage.open(folder/f'{name}.psd')[-1].smart_object
            assert list(obj.transform_box) == q and obj.data == (folder/'ink.png').read_bytes()
        else:
            run(folder, [dict(op='smart.place', path='ink.png', quad=q), dict(op='save', path=name+'.psd')])


def fixture(folder, reuse_inputs=False):
    inputs(folder, reuse_inputs)
    ops = list(cases())
    (folder/'cases.json').write_text(json.dumps(ops))
    reports = []
    for i, (name, cmd) in enumerate(ops):
        report = run(folder, [dict(op='open', path=name+'.psd'), cmd, dict(op='save', path=f'{i}.live.png'),
                              dict(op='save', path=f'{i}.psd')])[-1]
        assert report.pop('layer') == 1
        reports.append(report)
    (folder/'reports.json').write_text(json.dumps(reports))


def compare(folder):
    errors = []
    reports = json.loads((folder/'reports.json').read_text())
    for i, actual in enumerate(reports):
        ref = json.loads((folder/f'{i}.reply').read_text())
        if ref != actual:
            errors.append((i, actual, ref))
        for tag in ('', '.ref'):
            name = f'{i}{tag}.psd'
            obj = PSDImage.open(folder/name)[-1].smart_object
            assert obj.data == (folder/'ink.png').read_bytes(), name
            run(folder, [dict(op='open', path=name), dict(op='smart.replace', path='new.png'),
                         dict(op='save', path=f'{i}{tag}.new.png')])
        for tag in ('live', 'new', 'ref.new', 'blood'):
            src = 'live' if tag == 'live' else 'new'
            expected = (folder/f'{i}.{src}.rgba').read_bytes()
            data = ((folder/f'{i}.blood.rgba').read_bytes() if tag == 'blood' else
                    Image.open(folder/f'{i}.{tag}.png').convert('RGBA').convert('RGBa').tobytes())
            diff = ImageChops.difference(Image.frombytes('RGBA', (256, 256), data),
                                        Image.frombytes('RGBA', (256, 256), expected))
            peak = max(hi for _, hi in diff.getextrema())
            if peak > 1:
                errors.append((i, tag, peak, sum(v > 1 for v in diff.tobytes())))
    assert not errors, errors
    print(f'PhotoCraft: {len(reports)} Smart Object warp cases, {4*len(reports)} RGBA comparisons')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'smart_warp', 'engine-core')
        compare(folder)
