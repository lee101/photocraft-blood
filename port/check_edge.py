"""Layer Stroke: compare both editors' pixels, editable effects and distance fields."""
import json
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_overlay import compare as compare_overlays


def fixture(folder):
    style = 'layer.layerStyle.'
    base = dict(op=style+'stroke', color='#f75136', size=7)
    tint = dict(op=style+'colorOverlay', color='#f9c03b', opacity=38)
    grad = dict(base, fillType='gradient', stops=[[0, '#1288ba'], [.5, '#facd49'], [1, '#c01734']],
                angle=32, scale=75, size=20)
    tile = dict(base, fillType='pattern', pattern='Bricks', phaseX=1.5, phaseY=-3.25, patternScale=150)
    toggle = dict(op='layer.setEffectsVisible')
    groups = [[dict(op=style+'stroke')]]
    groups += [[dict(base, position=pos, size=n)] for pos, sizes in
               [('inside', [1, 5.5, 20]), ('center', [1, 9, 40]), ('outside', [1, 5.5, 19, 20, 30])]
               for n in sizes]
    groups += [[dict(base, position=p, opacity=46, overprint=True)] for p in ('inside', 'outside', 'center')]
    groups += [[dict(base, position=p, blend='Multiply', opacity=71)] for p in ('inside', 'outside', 'center')]
    groups += [[tint, dict(base, position='center', opacity=61)],
               [dict(base, position='outside'), dict(base, position='outside', size=24, color='#f3ea48', add=True)],
               [dict(base, position='center'), dict(base, position='inside', color='#65abff', add=True), dict(toggle, index=0)]]
    groups += [[dict(grad, position=p, style='shapeburst')] for p in ('inside', 'outside', 'center')]
    groups += [[dict(grad, position='outside')], [dict(grad, style='radial', dither=True, method='smooth')],
               [tile], [dict(tile, position='center', link=False)], [dict(tile, position='outside')]]
    cases = []
    for name in ('bare', 'paper', 'zero', 'inset'):
        mask = Image.new('L', (256, 256))
        draw = ImageDraw.Draw(mask)
        draw.ellipse((46, 45, 167, 173), fill=255)
        draw.rectangle((92, 69, 212, 211), fill=255)
        draw.ellipse((65, 68, 102, 114), fill=0)
        if name != "inset":
            draw.rectangle((0, 200, 36, 255), fill=255)
        if name != 'bare':
            draw.rectangle((103, 132, 161, 175), fill=128)
            draw.line((92, 212, 211, 212), fill=85)
            draw.ellipse((195, 27, 212, 49), fill=9)
        ink = Image.new('RGB', mask.size, '#42b4d1')
        ink.putalpha(mask)
        if name == 'inset':
            ink = Image.composite(ink, Image.new('RGBA', mask.size), mask.point(lambda x: 255 if x else 0))
        ink.save(folder/'ink.png')
        prep = [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png')]
        if name == 'zero':
            prep.append(dict(op='set_fill_opacity', value=0))
        run(folder, prep+[dict(op='save', path=name+'.psd')], background=0xff7841a9 if name == 'paper' else 0)
        start = dict(op='open', path=name+'.psd')
        batch = []
        for group in (groups[-3:] if name == 'inset' else groups):
            i = len(cases)
            cases.append(([start]+group, dict(toggle, index=0) if i % 2 else toggle))
            batch += [start]+group+[dict(op='save', path=f'{i}.{ext}') for ext in ('png', 'psd')]
        run(folder, batch)
    (folder/'ops.json').write_text(json.dumps(cases))


def compare(folder):
    def fields(path):
        fx = PSDImage.open(path)[-1].tagged_blocks.get_data(b'lfx2')
        strokes = fx.get(b'frameFXMulti') or [fx[b'FrFX']]
        return [(s[b'Styl'].enum, s[b'Sz  '].value, s[b'PntT'].enum, bool(s[b'overprint'])) for s in strokes]

    for i in range(90):
        assert fields(folder/f'{i}.psd') == fields(folder/f'{i}.ref.psd'), i
    compare_overlays(folder, 90)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
