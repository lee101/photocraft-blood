"""Check standalone fill layers in both editors, including edits after PSD import."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_vector import curve

solid = dict(op='layer.newFillLayer.solidColor', color='#e85326')
recolor = dict(op='layer.fill.solidColor.set', color='#2399ab')
gradient = dict(op='layer.newFillLayer.gradient', method='classic', smoothness=0,
                stops=[[0, '#112233'], [0.5, '#ff2200'], [1, '#08ea95']])
edit = dict(op='gradient.fill.set', angle=-33, reverse=True, offset=[3, -7], scale=85)
selection = [dict(op='path.set', path=dict(subpaths=[curve])), dict(op='path.toSelection')]
cases = [([solid], recolor), (selection+[solid], recolor),
         ([solid, recolor], dict(recolor, color=[0.2, 0.4, 0.6])),
         ([dict(op=gradient['op'], method='classic', smoothness=0, **{'from': '#993311'})], edit),
         ([dict(op=gradient['op'], method='classic', smoothness=0, **{'from': '#993311'}, to='#55ccee')], edit)]
for style in ('linear', 'radial', 'angle', 'reflected', 'diamond'):
    paint = dict(gradient, style=style, angle=30, offset=[10, -15], scale=80)
    cases += [([paint], edit),
              ([dict(paint, reverse=True, dither=True, transparency=[[0, 25], [1, 95]], midpoints=[0.25, 0.75])], edit),
              (selection+[paint], dict(edit, align=False)),
              (selection+[dict(paint, align=False)], dict(edit, align=True)),
              ([dict(op='gradient.fill.create', method='classic', style=style, **{'from': [50, 81]}, to=[155, 205], dither=False,
                     stops=gradient["stops"])], dict(op='gradient.fill.set', to=[224, 178]))]
for angle in (0, 90, -90, 45, 135):
    cases.append(([dict(gradient, angle=angle)], dict(op='gradient.fill.set', style='radial')))
cases += [([gradient, edit], dict(op='gradient.fill.set', stops=[[0, '#fe7711'], [1, '#00ffaa']])),
          ([dict(gradient, style='diamond'), dict(op='gradient.fill.set', aspectRatio=2)], edit),
          ([dict(gradient, style='radial'), dict(op='gradient.fill.set', aspectRatio=3)], edit)]


for method in ('classic', 'linear', 'perceptual', 'smooth'):
    for smoothness in (0, 50, 100):
        cases.append(([dict(gradient, method=method, smoothness=smoothness, angle=-37,
                            midpoints=[0.25, 0.75])], dict(edit, method='classic', smoothness=25)))
    cases.append(([dict(gradient, method=method, transparency=[[0, 12], [1, 94]])], edit))
cases.append(([dict(op=gradient['op'], stops=gradient['stops'])], edit))


for style in ('linear', 'radial', 'angle', 'diamond', 'reflected'):
    cases.append(([dict(gradient, style=style, method='stripes', angle=0)], edit))
cases += [
    ([gradient, dict(op='gradient.fill.set', method='stripes')], edit),
    ([dict(gradient, method='stripes', smoothness=60, transparency=[[0, 20], [1, 95]])], edit),
    ([dict(gradient, method='stripes', stops=[[0, '#dd0088'], [0.2, '#5500aa'], [0.8, '#ee7733']])], edit),
    ([dict(gradient, method='stripes', angle=0), dict(op='gradient.fill.set', method='perceptual')], edit),
]
midpoint_inputs = []
for method in ('classic', 'perceptual', 'linear', 'smooth'):
    source = len(cases)
    cases.append(([dict(gradient, method=method, angle=0, transparency=[[0, 20], [1, 90]])], edit))
    for mid in (25, 75):
        name = f'mid-{method}-{mid}'
        midpoint_inputs.append((source, name, mid))
        cases.append(([dict(op='open', path=name+'.psd')], edit))


pattern_start = len(cases)
for w, h in [(8, 6), (7, 6), (8, 5), (7, 5)]:
    base = dict(op='layer.newFillLayer.pattern', pattern='Custom Twill', link=False)
    change = dict(op='layer.fill.pattern.set', angle=-90)
    load = dict(op='pattern.import', path=f'{w}x{h}.pat')
    cases.append(([load, dict(base, angle=90)], change))
    cases.append(([load, dict(base, angle=270)], dict(change, angle=0, link=True)))
for scale in [1, 10, 25, 73, 100, 150, 1000]:
    create = dict(base, angle=33, scale=scale, phase=[2.25, -3.75], link=True)
    cases.append(([load, create], dict(change, angle=15, scale=85, phase=[0, 1])))
cases.append(([load, *selection, create], dict(change, link=False, angle=33)))
cases.append(([load, *selection, dict(base, phase=[-13, 7])], dict(change, link=True, angle=27)))
for preset in ['Checkerboard', 'Diagonal Lines', 'Dots', 'Grid', 'Bricks', 'Weave', 'Paper Noise']:
    cases.append(([dict(base, pattern=preset)], dict(change, angle=29, scale=115)))
cases.append(([dict(base, pattern='Paper Noise', scale=200)],
              dict(change, angle=0, scale=50, phase=[0.25, -0.75])))


def fixture(folder):
    for w, h in [(8, 6), (7, 6), (8, 5), (7, 5)]:
        tile = Image.new('RGBA', (256, 256))
        for y in range(h):
            for x in range(w):
                tile.putpixel((x, y), (x*36, y*48, (x*71+y*23) % 256, (x*93+y*37) % 256))
        tile.save(folder/'tile.png')
        run(folder, [dict(op='load', path='tile.png'), dict(op='select_rect', x0=0, y0=0, x1=w-1, y1=h-1),
                     dict(op='export_pat', name='Custom Twill', path=f'{w}x{h}.pat')], background=0)
    (folder/'ops.json').write_text(json.dumps(cases))
    ops = [dict(op='save', path='input.psd')]
    for i, (commands, _) in enumerate(cases):
        if commands[0]['op'] == 'open':
            run(folder, ops, background=0)
            ops = []
            source, name, mid = next(m for m in midpoint_inputs if m[1]+'.psd' == commands[0]['path'])
            # Keep the old pixels: PhotoCraft displays them until the first edit.
            # The post-edit comparisons exercise the altered descriptor.
            doc = PSDImage.open(folder/f'{source}.psd')
            doc[-1].tagged_blocks.get_data(b'GdFl')[b'Grad'][b'Trns'][-1][b'Mdpn'].value = mid
            doc.save(folder/(name+'.psd'))
        ops += commands + [dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd'),
                           dict(op='open', path='input.psd')]
    run(folder, ops, background=0)


def compare(folder):
    ops = []
    for i, (_, change) in enumerate(cases):
        for tag in ['ref', 'cache']:
            name = f'{i}.{tag}'
            ops += [dict(op='open', path=f'{i}.psd' if tag == 'cache' else f'{i}.ref.psd'),
                    dict(op='save', path=f'{name}.png'), change, dict(op='save', path=f'{name}.live.png'),
                    dict(op='save', path='edit.tif', tiff_layers=True, tiff_zip=True),
                    dict(op='open', path='edit.tif'), dict(op='layer.rasterize.fill'),
                    dict(op='save', path=f'{name}.edit.png')]
    run(folder, ops, background=0)
    failures = []
    for i, (ops, _) in enumerate(cases):
        psd = PSDImage.open(folder/f'{i}.psd')
        assert len(psd) == (1 if i >= pattern_start or ops[0]['op'] == 'gradient.fill.create' else 2), i
        if i >= pattern_start:
            assert psd[-1].kind == 'patternfill', i
            ref = PSDImage.open(folder/f'{i}.ref.psd')
            def pattern_id(doc):
                return doc[-1].tagged_blocks.get_data(b'PtFl')[b'Ptrn'][b'Idnt'].value.rstrip('\0')
            assert pattern_id(psd) == pattern_id(ref), i
        else:
            assert psd[-1].kind == ('solidcolorfill' if ops[-1]['op'].endswith(('solidColor', 'solidColor.set')) else 'gradientfill'), i
        assert psd[-1].has_mask(), i
        for suffix in ('', '.cache', '.ref', '.cache.edit', '.ref.edit'):
            name = f'{i}{suffix}'
            target = Image.frombytes('RGBA', (256, 256), (folder/f'{name}.rgba').read_bytes())
            if suffix.startswith('.cache'):
                # Comparing each parser to itself would miss a shared loss on export.
                other = name.replace('.cache', '.ref')
                reference = Image.frombytes('RGBA', target.size, (folder/f'{other}.rgba').read_bytes())
                assert max(v for _, v in ImageChops.difference(target, reference).getextrema()) <= 1, name
            if suffix.endswith('.edit'):
                live = Image.open(folder/f'{name[:-5]}.live.png').convert('RGBA')
                direct = Image.frombytes('RGBA', live.size, live.convert('RGBa').tobytes())
                assert max(v for _, v in ImageChops.difference(target, direct).getextrema()) <= 1, name
            actual = Image.open(folder/f'{name}.png').convert('RGBA')
            a = Image.frombytes('RGBA', actual.size, actual.convert('RGBa').tobytes())
            errors = [v for _, v in ImageChops.difference(a, target).getextrema()]
            if max(errors) > 1:
                failures.append((name, errors))
    assert not failures, failures
    print(f'PhotoCraft: {len(cases)} standalone fill cases, PSD both ways + edited layered TIFF within one RGBA level')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'paint', 'engine-core')
        compare(folder)
