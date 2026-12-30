"""Live shapes: compare pixels, then exchange editable shape layers in both directions."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_vector import curve, rect


def create(kind, **kw):
    return dict(op='shape.create', kind=kind, name='Copper', fill='#e25725',
                rect=[20.25, 36, 194, 176.5], **kw)


cases = [
    [create('rect')],
    [create('roundedRect', radii=[11, 95, 84, 5])],
    [create('ellipse')],
    [create('line', **{'from': [31, 202]}, to=[228, 19], weight=12)],
    [create('triangle')],
    [create('triangle', cornerRadius=17)],
    [create('polygon', sides=7, cornerRadius=10)],
    [create('star', sides=8, starRatio=0.39, fillsBox=True, cornerRadius=7)],
    [create('path', path=dict(subpaths=[curve, dict(knots=rect, op='subtract')]))],
    [create('rect'), dict(op='shape.edit', radii=40, fill='#4378e8', move=[-17, 20])],
    [create('ellipse'), dict(op='shape.edit', rect=[32, 18, 170, 123], name='Sky')],
    [create('polygon'), dict(op='shape.edit', sides=6, fillsBox=True)],
    [create('star'), dict(op='shape.edit', starRatio=0.72, cornerRadius=4)],
    [create('rect'), dict(op='shape.create', kind='ellipse', rect=[11, 48, 111, 126], addTo=2, append='subtract')],
    [dict(op='path.set', path=dict(subpaths=[curve])), dict(op='path.toShape', fill='#aec546', layerName='Leaf')],
    [create('line', **{'from': [30, 17]}, to=[197, 224]), dict(op='shape.edit', weight=14)],
]
for tolerance, feather in [(0.5, 0), (2, 0), (10, 0), (1.75, 4), (8, 12)]:
    cases.append([dict(op='path.set', path=dict(subpaths=[curve, dict(knots=rect, op='subtract')])),
                  dict(op='path.toSelection', feather=feather),
                  dict(op='select.convertToShape', tolerance=tolerance, name='Traced', fill='#2eb468')])


def arrow(a=(19, 224), b=(207, 34), weight=8, **kw):
    return create('line', **{'from': a}, to=b, weight=weight, **kw)


first_arrow = len(cases)
cases += [
    [arrow(arrowStart=True, arrowConcavity=-22.5)],
    [arrow(arrowEnd=True, arrowWidth=38.75, arrowLength=67.5, arrowConcavity=50)],
    [arrow(arrowStart=True, arrowEnd=True, arrowConcavity=-45)],
    [arrow((89, 90), (164, 90), arrowStart=True, arrowEnd=True, arrowConcavity=-50)],
    [arrow((131, 80), (131, 120), arrowEnd=True, arrowConcavity=-50)],
    [arrow(weight=22, arrowEnd=True, arrowWidth=22)],
    [arrow(weight=33, arrowStart=True, arrowWidth=7, arrowConcavity=31)],
    [arrow(weight=0, arrowStart=True, arrowEnd=True)],
    [arrow(arrowEnd=True), dict(op='shape.edit', arrowStart=True, arrowEnd=False, arrowLength=25)],
    [arrow(arrowEnd=True), dict(op='shape.edit', transform=[0, 1, -1, 0, 256, 0])],
    [arrow((24, 128), (150, 128), arrowStart=True), dict(op='shape.edit', transform=[1.5, 0, 0, 0.75, 0, 0])],
    [arrow(arrowEnd=True), dict(op='shape.edit', transform=[-1, 0, 0, 1, 256, 0])],
    [arrow(arrowStart=True), dict(op='shape.edit', transform=[1, 0, 0.25, 1, 0, 0])],
    [arrow(arrowWidth=63, arrowLength=77), dict(op='shape.edit', arrowEnd=True)],
    [arrow(arrowStart=True, arrowEnd=True), dict(op='shape.edit', arrowStart=False, arrowEnd=False)],
]
first_outline = len(cases)
base = dict(color='#2368db', width=9.5)
for kind in ('rect', 'ellipse', 'star', 'roundedRect'):
    for align in ('center', 'inside', 'outside'):
        cases.append([create(kind, stroke=dict(base, align=align))])
for cap in ('butt', 'square', 'round'):
    for join in ('bevel', 'round', 'miter'):
        cases.append([dict(op='shape.create', kind='path', name='Open', fill=None,
                           path=dict(subpaths=[dict(knots=[[20, 205], [98, 44], [130, 208], [222, 114]], closed=False)]),
                           stroke=dict(base, cap=cap, join=join, miterLimit=3, opacity=75, align='outside'))])
for pattern, offset in [([2, 1], 0), ([0, 2], 0), ([4, 1, 2], -1.25), ([8, 3], 2)]:
    cases.append([create('rect', stroke=dict(base, cap='round', dashes=pattern, dashOffset=offset))])
cases += [
    [create('ellipse', stroke=dict(base, dashes=[3, 1], dashOffset=1, cap='square'))],
    [create('path', path=dict(subpaths=[curve, dict(knots=rect, op='subtract')]), stroke=dict(base, align='inside'))],
    [create('triangle', stroke=base), dict(op='shape.edit', stroke=dict(opacity=50, join='round'))],
    [create('rect', stroke=base), dict(op='shape.edit', stroke=None)],
    [create('roundedRect', stroke=base), dict(op='shape.edit', fill=None)],
    [create('rect', stroke=base), dict(op='shape.edit', stroke=dict(width=0))],
]
cases += [
    [create('rect', stroke=dict(base, color='#2368db80', opacity=50))],
    [create('roundedRect', stroke=dict(base, join='round', dashes=[4, 2], dashOffset=-1.75))],
    [create('ellipse', stroke=dict(base, dashes=[2, 1])), dict(op='shape.edit', stroke=dict(dashes=None))],
    [create('star', stroke=dict(base, join='round'), cornerRadius=8)],
    [create('polygon', stroke=dict(base, join='bevel', align='inside'), sides=6, cornerRadius=16)],
    [create('rect', stroke=dict(base, dashes=[200, 3], cap='square'))],
    [create('rect', stroke=base), dict(op='shape.edit', fill='#aabbcc', stroke=dict(width=6, align='outside'))],
]
cases += [
    [create('rect', stroke=dict(base, cap='round', dashes=[2, 3])), dict(op='path.style.copyStroke'),
     dict(op='shape.edit', stroke=None, radii=25), dict(op='path.style.pasteStroke')],
    [create('ellipse'), dict(op='path.style.copyStroke'), dict(op='shape.edit', stroke=base),
     dict(op='path.style.pasteStroke')],
    [create('rect', stroke=base), dict(op='path.style.copyFill'), dict(op='shape.edit', fill=None),
     dict(op='path.style.pasteFill')],
]
first_ramp = len(cases)


def gradient(style, **kw):
    return dict(gradient=dict(style=style, stops=[[0, '#372279'], [0.375, '#fd885a'], [1, '#28cfb0']], **kw))


for style in ['linear', 'radial', 'angle', 'reflected', 'diamond']:
    for align in [True, False]:
        paint = gradient(style, angle=33, scale=82, reverse=True, offset=[0.125, -0.0625], midpoints=[0.25, 0.65],
                         opacityStops=[[0, 0.25], [0.5, 1], [1, 0.5]], align=align, aspectRatio=1.5, dither=not align)
        cases.append([dict(create('ellipse'), fill=paint)])
    cases.append([create('roundedRect', stroke=dict(width=12, fill=gradient(style, angle=45), align='outside'))])
cases += [
    [dict(create('rect'), fill=dict(gradient={}))],
    [dict(create('rect'), fill=dict(gradient=dict(stops=[[0, '#ff8800'], [0.5, '#ffbb33'], [0.5, '#0000ff'], [1, '#00ffff']])))],
    [dict(create('path', path=dict(subpaths=[curve])), fill=gradient('linear', angle=-24))],
    [dict(create('triangle'), fill=gradient('radial'), stroke=dict(width=12, fill=gradient('diamond'), opacity=50))],
    [dict(create('rect'), fill=gradient('angle')), dict(op='path.style.copyFill'),
     dict(op='shape.edit', fill='#334455'), dict(op='path.style.pasteFill')],
    [dict(create('ellipse'), fill=None, stroke=dict(width=15, color=gradient('reflected'), dashes=[3, 2], cap='round'))],
]
for angle in (0, 90, 180, -90):
    cases.append([dict(create('roundedRect'), fill=gradient('linear', angle=angle, midpoints=[0.35, 0.75]))])
for paint in ['fill', 'stroke']:
    cases.append([dict(create('ellipse'), fill=gradient('linear'), stroke=dict(width=12, color=gradient('radial'))),
                  dict(op='shape.edit', gradientStop=dict(paint=paint, index=1, color=[0.2, 0.4, 0.6]))])
cases += [
    [dict(create('rect'), fill=dict(gradient=dict(angle=0, stops=[[0, '#ff005580'], [1, '#0099ffff']])))],
    [dict(create('ellipse'), fill=dict(gradient=dict(stops=[[1, '#0088aa'], [0, '#0000ff'], [0.25, '#ffcc33']],
                                                   angle=56, scale=117, midpoints=[0.35, 0.75])))],
    [dict(create('star'), fill=gradient('reflected', reverse=True, dither=True), stroke=dict(width=4, color='#222222'))],
    [create('rect', stroke=dict(width=9, fill=gradient('angle', angle=-90, reverse=True))),
     dict(op='path.style.copyStroke'), dict(op='shape.edit', stroke=None), dict(op='path.style.pasteStroke')],
    [dict(create('rect'), fill=gradient('radial')), dict(op='shape.edit', fill='#4080c0')],
    [dict(create('polygon'), fill=gradient('linear', angle=135, scale=72, dither=True)),
     dict(op='shape.edit', stroke=dict(width=5, fill=gradient('reflected', scale=50)))],
]
# Exercise a real stop edit after importing the other editor's PSD. The
# gradient-to-solid control intentionally has no stop left to edit.
ramp_edits = []
for commands in cases[first_ramp:]:
    edit = dict(op='shape.edit', stroke=dict(width=8, opacity=60), move=[4, -2])
    initial = commands[0]
    if 'fill' not in commands[-1] or len(commands) == 1:
        paint = 'fill' if isinstance(initial.get('fill'), dict) else 'stroke'
        edit['gradientStop'] = dict(paint=paint, index=1, color=[0.8, 0.4, 0.2])
    ramp_edits.append(edit)

# Align Edges uses the painted bounds of the entire shape, not the anchors.
first_aligned = len(cases)
for kind in ('rect', 'ellipse', 'roundedRect', 'star'):
    for align in (None, 'center', 'inside', 'outside'):
        params = dict(useAlignedRendering=True)
        if align:
            params['stroke'] = dict(base, align=align)
        cases.append([create(kind, **params)])
cases += [
    [dict(create('rect'), rect=[10.5, 15.5, 128.5, 98.5], useAlignedRendering=True)],
    [dict(create('rect'), rect=[-10.5, -7.75, 128.5, 98.5], useAlignedRendering=True)],
    [dict(create('rect'), rect=[20.25, 75.25, 0.375, 40.5], useAlignedRendering=True)],
    [create('path', path=dict(subpaths=[curve, dict(knots=rect, op='subtract')]), useAlignedRendering=True)],
    [dict(create('ellipse'), fill=gradient('radial'), useAlignedRendering=True)],
    [create('rect', stroke=dict(base, cap='round', dashes=[2, 3]), useAlignedRendering=True),
     dict(op='path.style.copyStroke'), dict(op='shape.edit', stroke=None, useAlignedRendering=False),
     dict(op='path.style.pasteStroke')],
    [dict(create('rect'), fill=None, stroke=dict(base, align='outside'), useAlignedRendering=True)],
    [create('rect', stroke=dict(base, opacity=0), useAlignedRendering=True)],
    [create('triangle'), dict(op='shape.edit', useAlignedRendering=True)],
    [create('polygon', useAlignedRendering=True), dict(op='shape.edit', useAlignedRendering=False)],
]
for cap in ('round', 'butt', 'square'):
    for width in (0.25, 3.5):
        cases.append([dict(op='shape.create', kind='path', name='Hairline', fill=None, useAlignedRendering=True,
                           path=dict(subpaths=[dict(knots=[[12.75, 50.125], [224.5, 50.125]], closed=False)]),
                           stroke=dict(base, cap=cap, align='outside', width=width))])
for initial, flags in [(True, {}), (False, dict(useAlignedRendering=True)), (True, dict(useAlignedRendering=False))]:
    cases.append([create('rect', useAlignedRendering=initial),
                  dict(op='shape.create', kind='ellipse', rect=[11.5, 48, 111.25, 126],
                       addTo=2, append='subtract', **flags)])
for i in range(first_aligned, len(cases)):
    ramp_edits.append(dict(op='shape.edit', useAlignedRendering=False) if i % 2 == 0 else
                      dict(op='shape.edit', move=[3, 4], stroke=dict(width=7.25)))
first_texture = len(cases)
texture = dict(pattern='Twill', scale=73)
brick = dict(pattern='Bricks', scale=125)
for kind in ('rect', 'ellipse', 'roundedRect', 'polygon', 'star'):
    for scale in (100, 50, 175):
        cases.append([dict(create(kind), fill=dict(pattern='Weave', scale=scale))])
        ramp_edits.append(dict(op='shape.edit', move=[-37, 11]))
for align in ('inside', 'outside', 'center'):
    for fill in (None, texture, gradient('linear'), '#663366'):
        stroke = dict(width=11.5, fill=brick, opacity=70, align=align, dashes=[2, 1])
        cases.append([dict(create('ellipse'), fill=fill, stroke=stroke)])
        ramp_edits.append(dict(op='shape.edit', stroke=dict(width=8), move=[3, 19]))
placed_source = len(cases) + 2
for face, edge in [(texture, gradient('radial')), (brick, texture), (texture, texture)]:
    cases.append([dict(create('rect'), rect=[-8.5, 13.75, 200, 170], fill=face,
                       stroke=dict(width=13, color=edge), useAlignedRendering=True)])
    ramp_edits.append(dict(op='shape.edit', useAlignedRendering=False, move=[30, -21]))
cases += [[dict(create('ellipse'), fill=brick), dict(op='shape.edit', fill='#ff3344')],
          [create('rect'), dict(op='shape.edit', fill=texture)],
          [dict(create('polygon'), fill=brick), dict(op='path.style.copyFill'),
           dict(op='shape.edit', fill=None), dict(op='path.style.pasteFill')]]
ramp_edits += [dict(op='shape.edit', move=[4, 1])] * 3
placements = [(90, False, 0, 0, 100), (-90, True, 0, 0, 100),
              (35, True, -1.75, 4.5, 11), (-25, False, 7.25, -2, 175)]
redraw = dict(op='shape.edit', rect=[15.5, 28, 190, 147], stroke=dict(width=18))
outline_edit = dict(op='shape.edit', stroke=dict(width=6.5, color='#7335d5'))
arrow_edit = dict(op='shape.edit', arrowEnd=True, arrowWidth=57.5, weight=11)
edit = dict(op='shape.edit', rect=[17, 18.5, 173, 209], radii=[5, 7, 22, 54], fill='#3475ad')


def fixture(folder):
    tile = Image.new('RGBA', (256, 256))
    for y in range(9):
        for x in range(13):
            tile.putpixel((x, y), (20*x, 29*y, (x*71+y*23) % 256, (x*93+y*37) % 256))
    tile.save(folder/'tile.png')
    run(folder, [dict(op='load', path='tile.png'), dict(op='select_rect', x0=0, y0=0, x1=12, y1=8),
                 dict(op='export_pat', name='Twill', path='tile.pat')], background=0)
    (folder/'ops.json').write_text(json.dumps([cases, edit, first_arrow, arrow_edit, first_outline, outline_edit, first_ramp, ramp_edits, first_texture]))
    ops = [dict(op='save', path='input.psd')]
    for i, commands in enumerate(cases):
        if i >= first_texture:
            ops.append(dict(op='pattern.import', path='tile.pat'))
        ops += commands + [dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd'),
                           dict(op='open', path='input.psd')]
    run(folder, ops, background=0)
    # The JSON shape commands expose name and scale only. Exercise the other
    # placement fields through PSD and force a new render by editing geometry.
    for i, (angle, link, x, y, scale) in enumerate(placements):
        doc = PSDImage.open(folder/f'{placed_source}.psd')
        blocks = doc[1].tagged_blocks
        for sign, paint in [(1, blocks.get_data(b'PtFl')),
                            (-1, blocks.get_data(b'vstk')[b'strokeStyleContent'])]:
            paint[b'Angl'].value = sign*angle
            paint[b'Algn'].value = link
            paint[b'Scl '].value = scale
            paint[b'phase'][b'Hrzn'].value = sign*x
            paint[b'phase'][b'Vrtc'].value = sign*y
        doc.save(folder/f'placed{i}.psd')
    (folder/'placement.json').write_text(json.dumps([len(placements), redraw]))


def compare(folder):
    ops = []
    for i in range(len(cases)):
        ops += [dict(op='open', path=f'{i}.ref.psd'), dict(op='save', path=f'{i}.read.png')]
    edits = ['edit']
    for i in range(len(placements)):
        edits.append(f'placed{i}')
        ops += [dict(op='open', path=f'placed{i}.psd'), dict(op='save', path=f'cached{i}.png'), redraw,
                dict(op='save', path='placed.tif', tiff_layers=True, tiff_zip=True),
                dict(op='open', path='placed.tif'), redraw, dict(op='shape.rasterize'),
                dict(op='save', path=f'placed{i}.png')]
    for i in range(first_arrow, first_outline):
        # Shearing turns the line into an arbitrary path, not a live primitive.
        if cases[i][-1].get('transform') == [1, 0, 0.25, 1, 0, 0]:
            continue
        edits.append(f'arrow{i}')
        ops += [dict(op='open', path=f'{i}.ref.psd'), arrow_edit,
                dict(op='save', path='arrow.tif', tiff_layers=True, tiff_zip=True),
                dict(op='open', path='arrow.tif'), dict(op='save', path=f'arrow{i}.png')]
    for i in range(first_outline, len(cases)):
        edits.append(f'outline{i}')
        ops += [dict(op='open', path=f'{i}.ref.psd'), ramp_edits[i-first_ramp] if i >= first_ramp else outline_edit,
                dict(op='save', path='outline.tif', tiff_layers=True, tiff_zip=True),
                dict(op='open', path='outline.tif'), dict(op='shape.rasterize'),
                dict(op='save', path=f'outline{i}.png')]
    ops += [dict(op='open', path='1.ref.psd'), edit,
            dict(op='save', path='edit.tif', tiff_layers=True, tiff_zip=True),
            dict(op='open', path='edit.tif'), dict(op='save', path='edit.psd'),
            dict(op='shape.rasterize'), dict(op='save', path='flat.psd'),
            dict(op='save', path='edit.png')]
    run(folder, ops, background=0)
    failures = []
    for i in range(len(placements)):
        original = Image.open(folder/f'{placed_source}.png').convert('RGBa')
        cached = Image.open(folder/f'cached{i}.png').convert('RGBa')
        assert original.tobytes() == cached.tobytes(), i
    for i in [*range(len(cases)), *edits]:
        target = Image.frombytes('RGBA', (256, 256), (folder/f'{i}.rgba').read_bytes())
        if isinstance(i, int):
            cache = Image.frombytes('RGBA', target.size, (folder/f'{i}.cache.rgba').read_bytes())
            assert max(m for _, m in ImageChops.difference(target, cache).getextrema()) <= 1, i
            assert PSDImage.open(folder/f'{i}.psd')[1].kind == 'shape'
        for suffix in ([''] if isinstance(i, str) else ['', '.read']):
            actual = Image.open(folder/f'{i}{suffix}.png').convert('RGBA')
            # Compare premultiplied bytes, including transparent RGB.
            a = Image.frombytes('RGBA', actual.size, actual.convert('RGBa').tobytes())
            expected = target
            masked = folder/f'{i}.masked.rgba'
            if suffix == '.read' and masked.exists():
                # Compare the masked fill with PhotoCraft's own PSD reopen.
                expected = Image.frombytes('RGBA', target.size, masked.read_bytes())
            errors = [v for _, v in ImageChops.difference(a, expected).getextrema()]
            if max(errors) > 1:
                failures.append((i, suffix, errors))
    assert not failures, failures
    assert PSDImage.open(folder/'edit.psd')[1].kind == 'shape'
    assert PSDImage.open(folder/'flat.psd')[1].kind == 'pixel'
    print(f'PhotoCraft: {len(cases)} shape grids both ways within one premultiplied RGBA level; PSD to TIFF edit and rasterize OK')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'shape', 'engine-core')
        compare(folder)
