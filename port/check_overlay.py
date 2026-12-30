"""Compare Color and Gradient Overlay edits to the pinned PhotoCraft CPU renderer."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops

from check_fill import run
from check_fx import oracle


def fixture(folder):
    ink = Image.frombytes('RGB', (256, 256), bytes(
        v for y in range(256) for x in range(256) for v in (x, y, (x*73+y) % 256)))
    ink.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(folder/'paper.png')
    ink.putalpha(Image.frombytes('L', ink.size, bytes((i*47+i//256) % 256 for i in range(65536))))
    ink.save(folder/'ink.png')
    style = 'layer.layerStyle.'
    hot = dict(op=style+'colorOverlay', color='#ee6933', opacity=63)
    cool = dict(op=style+'colorOverlay', color='#2470ec', opacity=43, add=True)
    toggle = dict(op='layer.setEffectsVisible')
    grad = dict(op=style+'gradientOverlay')
    sweep = dict(grad, stops=[[0, '#1b3897'], [.375, '#1cdabd'], [1, '#fbd04d']],
                 angle=31, scale=67, offset=[.0625, -.125])
    cases = []
    for name in ('bare', 'paper', 'zero', 'odd'):
        batch = []
        prep = [dict(op='load', path='paper.png')] if name == 'paper' else []
        prep += [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png')]
        if name == 'zero':
            prep.append(dict(op='set_fill_opacity', value=0))
        if name == 'odd':
            alpha = Image.new('L', ink.size)
            alpha.paste(96, (21, 42, 240, 236))
            alpha.paste(224, (27, 48, 228, 199))
            ink.putalpha(alpha)
            ink.save(folder/'odd.png')
            prep[-1]['path'] = 'odd.png'
        run(folder, prep+[dict(op='save', path=name+'.psd')], background=0)
        start = dict(op='open', path=name+'.psd')
        groups = [[dict(op=style+'colorOverlay')], [hot, cool], [hot, cool, toggle],
                  [hot, cool, dict(toggle, index=0)], [hot, cool, dict(op=style+'clear', effect=0)],
                  [dict(op=style+'replace', effects=[dict(kind='colorOverlay', params=dict(color='#23ef83')),
                                                    dict(kind='colorOverlay', params=dict(enabled=False))])]]
        groups += [[dict(hot, blend=m)] for m in ('Normal', 'Multiply', 'Screen', 'Overlay', 'Soft Light')]
        if name == 'odd':
            groups = []
        groups += [[grad], [dict(sweep, reverse=True, scale=150)],
                   [dict(sweep, opacityStops=[[0, 15], [.5, 100], [1, 40]], opacity=72)],
                   [dict(sweep, dither=True, blend='Multiply')], [sweep, hot],
                   [sweep, dict(grad, add=True, style='radial', reverse=True), dict(toggle, index=0)]]
        groups += [[dict(sweep, style=k)] for k in ('linear', 'radial', 'reflected', 'diamond', 'angle')]
        groups += [[dict(sweep, method=k, smoothness=78)] for k in ('classic', 'smooth', 'perceptual', 'linear')]
        for group in groups:
            i = len(cases)
            cases.append(([start]+group, dict(toggle, index=0) if i % 2 else toggle))
            batch += [start]+group+[dict(op='save', path=f'{i}.{ext}') for ext in ('png', 'psd')]
        run(folder, batch)
    (folder/'ops.json').write_text(json.dumps(cases))


def compare(folder, count=93, *, reduced_psd=False):
    cases = json.loads((folder/'ops.json').read_text())
    failures = []

    def check(name, target):
        actual = Image.open(folder/f'{name}.png').convert('RGBA').convert('RGBa')
        ref = Image.frombytes('RGBa', (256, 256), (folder/f'{target}.rgba').read_bytes())
        err = [v for _, v in ImageChops.difference(ref, actual).getextrema()]
        if max(err) > 1:
            failures.append((name, err))

    assert len(cases) == count
    for i, (_, edit) in enumerate(cases):
        batch = []
        for src, tag in [(str(i), 'cache'), (f'{i}.ref', 'ref')]:
            name = f'{i}.{tag}'
            batch += [dict(op='open', path=src+'.psd'), dict(op='save', path=name+'.png'),
                      edit, dict(op='save', path='edit.tif', tiff_layers=True, tiff_zip=True),
                      dict(op='open', path='edit.tif'), dict(op='save', path=name+'.edit.png'),
                      edit, dict(op='save', path=name+'.undo.png')]
        run(folder, batch)
        check(i, i)
        for tag in ('cache', 'ref'):
            name = f'{i}.{tag}'
            check(name, name)
            check(name+'.edit', name+'.edit')
            check(name+'.edit', f'{i}.ref.edit')
            if reduced_psd:
                check(name, f'{i}.ref')
                check(name+'.undo', f'{i}.ref')
            else:
                check(name+'.undo', i)
    assert not failures, failures
    print(f'PhotoCraft: {len(cases)} overlay cases, PSD both ways + edited TIFF within one premultiplied RGBA level')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
