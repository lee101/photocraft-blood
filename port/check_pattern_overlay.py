"""Render linked, unlinked and mixed Pattern Overlay stacks in both editors."""
import json
from pathlib import Path
import tempfile

from PIL import Image
from psd_tools import PSDImage
from psd_tools.constants import Tag

from check_fill import run
from check_fx import oracle
from check_overlay import compare as compare_overlays


def prepare_tiles(folder):
    ink = Image.new('RGBA', (256, 256))
    ink.paste((163, 201, 72, 89), (17, 35, 218, 234))
    ink.paste((32, 136, 109, 255), (20, 44, 205, 198))
    ink.save(folder/'ink.png')
    tile = Image.new('RGBA', (256, 256))
    for y in range(5):
        for x in range(8):
            tile.putpixel((x, y), (x*36, y*48, (x*71+y*23) % 256, (x*93+y*37) % 256))
    tile.save(folder/'tile.png')
    run(folder, [dict(op='load', path='tile.png'), dict(op='select_rect', x0=0, y0=0, x1=7, y1=4),
                 dict(op='export_pat', name='Custom Twill', path='twill.pat')], background=0)


def fixture(folder):
    prepare_tiles(folder)
    style = 'layer.layerStyle.'
    base = dict(op=style+'patternOverlay')
    twill = dict(base, pattern='Custom Twill')
    load = dict(op='pattern.import', path='twill.pat')
    toggle = dict(op='layer.setEffectsVisible')
    cases = []
    for name in ('bare', 'paper', 'zero', 'anchored'):
        prep = [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png')]
        if name == 'zero':
            prep.append(dict(op='set_fill_opacity', value=0))
        run(folder, prep+[dict(op='save', path=name+'.psd')], background=0xff285b97 if name == 'paper' else 0)
        start = dict(op='open', path=name+'.psd')
        groups = [[base], [load, twill], [load, dict(twill, link=False, angle=90)],
                  [load, dict(twill, link=False, angle=-90)], [load, dict(twill, angle=28, scale=63)],
                  [load, dict(twill, angle=-45, scale=10, phaseX=1.25, phaseY=-3.75)],
                  [dict(base, pattern='Bricks', opacity=58, blend='Multiply')],
                  [dict(base, pattern='Dots'), dict(op=style+'colorOverlay', opacity=20),
                   dict(op=style+'gradientOverlay', opacity=37)],
                  [dict(base, pattern='Paper Noise'), dict(base, pattern='Grid')]]
        groups += [[load, dict(twill, link=link, scale=scale, phaseX=-2.5, phaseY=1.5)]
                   for link in (False, True) for scale in (50, 100, 150, 200)]
        if name == 'anchored':
            psd = PSDImage.open(folder/'anchored.psd')
            psd[-1].tagged_blocks.set_data(Tag.REFERENCE_POINT, [12.75, -13.25])
            psd.save(folder/'anchored.psd')
            move = dict(op='layer.translate', dx=10, dy=-5)
            groups = [[load, twill], [load, twill, move], [load, dict(twill, link=False), move],
                      [dict(base, pattern='Weave', angle=47), move],
                      [dict(base, pattern='Diagonal Lines', scale=1000, phaseX=-1.5)],
                      [dict(base, pattern='Paper Noise', scale=1)]]
        batch = []
        for group in groups:
            i = len(cases)
            cases.append(([start]+group, dict(toggle, index=0) if i % 2 else toggle))
            batch += [start]+group+[dict(op='save', path=f'{i}.{ext}') for ext in ('png', 'psd')]
        run(folder, batch)
    (folder/'ops.json').write_text(json.dumps(cases))


def compare(folder):
    def tile_id(path):
        fx = PSDImage.open(path)[-1].tagged_blocks.get_data(b'lfx2')
        return fx[b'patternFill'][b'Ptrn'][b'Idnt'].value.rstrip('\0')
    for i in range(57):
        assert tile_id(folder/f'{i}.psd') == tile_id(folder/f'{i}.ref.psd'), i
        if i >= 51:
            def origin(path):
                return tuple(PSDImage.open(path)[-1].tagged_blocks.get_data(Tag.REFERENCE_POINT))
            assert origin(folder/f'{i}.psd') == origin(folder/f'{i}.ref.psd'), i
    compare_overlays(folder, 57)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
