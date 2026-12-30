"""Check embedded pattern and preset textures on PhotoCraft bevels."""
import json
from pathlib import Path
import tempfile

from psd_tools import PSDImage
from psd_tools.constants import Tag

from check_fill import run
from check_fx import oracle
from check_overlay import compare as compare_overlays
from check_pattern_overlay import prepare_tiles


def fixture(folder):
    prepare_tiles(folder)
    style = 'layer.layerStyle.'
    base = dict(op=style+'bevelEmboss', texture='Bricks')
    twill = dict(base, texture='Custom Twill')
    load = dict(op='pattern.import', path='twill.pat')
    toggle = dict(op='layer.setEffectsVisible')
    cases = []
    for name in ('bare', 'paper', 'zero', 'anchored'):
        prep = [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png')]
        if name == 'zero':
            prep.append(dict(op='set_fill_opacity', value=0))
        run(folder, prep+[dict(op='save', path=name+'.psd')], background=0xff285b97 if name == 'paper' else 0)
        start = dict(op='open', path=name+'.psd')
        groups = [[base], [load, twill], [load, dict(twill, textureLink=False, textureScale=200)],
                  [load, dict(twill, textureScale=50, textureInvert=True, textureDepth=70)],
                  [dict(base, texture='Dots', textureDepth=-130, technique='chiselHard')],
                  [dict(base, style='outer')], [dict(base, style='emboss', texture='Grid')],
                  [dict(base, style='pillow', texture='Weave', soften=2)],
                  [dict(base, style='stroke'), dict(op=style+'stroke', size=7, position='center')],
                  [dict(base, texture='Paper Noise', textureScale=60), dict(op=style+'patternOverlay', pattern='Dots')]]
        if name == 'anchored':
            psd = PSDImage.open(folder/'anchored.psd')
            psd[-1].tagged_blocks.set_data(Tag.REFERENCE_POINT, [12.75, -13.25])
            psd.save(folder/'anchored.psd')
            move = dict(op='layer.translate', dx=10, dy=-5)
            groups = [[load, twill], [load, twill, move],
                      [load, dict(twill, textureLink=False), move], [dict(base, texture='Weave', textureScale=150)]]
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
        e = fx[b'ebbl']
        assert bool(e[b'useTexture'])
        return (e[b'Ptrn'][b'Idnt'].value.rstrip('\0'), bool(e[b'InvT']), bool(e[b'Algn']),
                round(e[b'Scl '].value, 3), round(e[b'textureDepth'].value, 3))
    for i in range(34):
        assert tile_id(folder/f'{i}.psd') == tile_id(folder/f'{i}.ref.psd'), i
        if i >= 30:
            def origin(path):
                return tuple(PSDImage.open(path)[-1].tagged_blocks.get_data(Tag.REFERENCE_POINT))
            assert origin(folder/f'{i}.psd') == origin(folder/f'{i}.ref.psd'), i
    compare_overlays(folder, 34)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
