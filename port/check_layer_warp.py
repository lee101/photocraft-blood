"""Warp raster layers in both engines, then exchange PSDs in both directions."""
from pathlib import Path
import json
import subprocess
import tempfile

from PIL import Image, ImageChops

from check_fx import binary, oracle
from check_marquee import rect


def warp(**kw):
    return dict(op='edit.transform.warp', **kw)


def cases():
    styles = ('arc arcLower arcUpper arch bulge shellLower shellUpper flag wave '
              'fish rise fisheye inflate squeeze twist').split()
    for method in ('nearest', 'bilinear', 'bicubic'):
        for i, style in enumerate(styles):
            yield [warp(style=style, bend=-61 if i % 2 else 47, interpolation=method,
                        vertical=i % 3 == 0, hDistort=13, vDistort=-7)]
        points = [[50+52*x, 64+40*y] for y in range(4) for x in range(4)]
        points[0] = [197, 175]
        points[5] = [178, 142]
        yield [warp(mesh=dict(us=[0, 1], vs=[0, 1], points=points), interpolation=method)]
        yield [warp(style='cylinder', values=[54, 180, 207, 66, -.2, .25, .55], interpolation=method)]
        yield [warp(style='wave', rect=[76, 85, 166, 145], interpolation=method)]
        selected = [rect(62, 75, 129, 99, ellipse=True, feather=2.5),
                    warp(style='flag', interpolation=method)]
        yield selected
        yield selected+[dict(op='layer.layerMask.revealSelection')]
        yield [warp(warp=dict(style='custom', bounds=[50, 64, 206, 184],
                    mesh=dict(us=[0, .375, 1], vs=[0, 1],
                              points=[[x, 64+40*y+(32 if x == 108 else 0)]
                                      for y in range(4) for x in (50, 69, 89, 108, 141, 174, 206)])),
                    interpolation=method)]
    for action in ('revealSelection', 'hideSelection'):
        for selected in (False, True):
            for linked in (False, True):
                yield [rect(63, 74, 119, 85, ellipse=True, feather=2.5),
                       dict(op='layer.layerMask.'+action),
                       dict(op='layer.layerMask.linked', linked=linked),
                       *([rect(90, 56, 81, 117, ellipse=True)] if selected else []),
                       warp(style='twist', bend=68)]
    yield [warp(style='flag')]
    yield [warp(style='flag', bend=0)]


def run(folder, steps):
    path = folder/'job.json'
    path.write_text(json.dumps(dict(width=256, height=256, background=0, commands=steps)))
    result = subprocess.run([binary, '--script', 'job.json'], cwd=folder, text=True,
                            stdout=subprocess.PIPE, check=True)
    return [json.loads(s) for s in result.stdout.splitlines() if s.startswith('{')]


def fixture(folder):
    pix = Image.new('RGBA', (256, 256))
    for y in range(64, 184):
        for x in range(50, 206):
            pix.putpixel((x, y), ((x*23) % 256, (y*17) % 256, (x*3+y*7) % 256,
                                  255 if x < 77 else 24+(x*7+y*5) % 232))
    pix.save(folder/'ink.png')
    run(folder, [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png'),
                 dict(op='save', path='input.psd')])
    ops = list(cases())
    (folder/'operations.json').write_text(json.dumps(ops))
    replies = []
    for i, commands in enumerate(ops):
        reports = run(folder, [dict(op='open', path='input.psd')]+commands+[
            dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd')])
        replies.append(next(r for r in reports if 'changed' in r and 'layer' in r))
    (folder/'reports.json').write_text(json.dumps(replies))


def compare(folder):
    replies = json.loads((folder/'reports.json').read_text())
    failures = []
    for i, report in enumerate(replies):
        ref = json.loads((folder/f'{i}.reply').read_text())
        if ref != report:
            failures.append((i, report, ref))
        run(folder, [dict(op='open', path=f'{i}.ref.psd'), dict(op='save', path=f'{i}.ref.png')])
        expected = Image.frombytes('RGBA', (256, 256), (folder/f'{i}.ref.rgba').read_bytes())
        for name in (f'{i}.png', f'{i}.ref.png', f'{i}.blood.rgba'):
            raw = ((folder/name).read_bytes() if name.endswith('rgba') else
                   Image.open(folder/name).convert('RGBA').convert('RGBa').tobytes())
            diff = ImageChops.difference(Image.frombytes('RGBA', expected.size, raw), expected)
            peak = max(hi for _, hi in diff.getextrema())
            if peak > 1:
                failures.append((name, peak, sum(v > 1 for v in diff.tobytes())))
    assert not failures, failures
    print(f'PhotoCraft: {len(replies)} layer warp replies, {3*len(replies)} premultiplied RGBA comparisons')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'layer_warp', 'engine-core')
        compare(folder)
