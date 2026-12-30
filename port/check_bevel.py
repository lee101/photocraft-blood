"""PhotoCraft Bevel and Emboss: live render, PSD exchange and edited layered TIFF."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_overlay import compare as compare_overlays
from check_shadow import render_groups


def groups():
    style = 'layer.layerStyle.'
    result = []
    for name in ('inner', 'outer', 'emboss', 'pillow'):
        base = dict(op=style+'bevelEmboss', style=name)
        local = dict(base, useGlobalLight=False, angle=-35, altitude=47, depth=220, size=13)
        color = dict(local, highlightBlend='Normal', highlightColor='#f8c163', highlightOpacity=85,
                     shadowBlend='Normal', shadowColor='#901545', shadowOpacity=34)
        result += [[base], [dict(base, size=1)], [dict(base, size=8.5, soften=3)],
                   [local], [dict(local, direction='down')], [color], [dict(color, depth=10)],
                   [dict(base, glossContour='Ring', glossAntiAlias=True)],
                   [dict(base, contour=True, contourName='Cone', contourAntiAlias=True)],
                   [dict(local, contour=True, contourName='Gaussian', contourRange=75)],
                   [dict(op=style+'globalLight', angle=-60, altitude=63), base],
                   [base, dict(op=style+'stroke', size=4, position='center')],
                   [color, dict(op=style+'innerGlow'), dict(op=style+'dropShadow')]]
        for technique in ('chiselHard', 'chiselSoft'):
            chisel = dict(local, technique=technique)
            result += [[chisel], [dict(chisel, size=4, direction='down')],
                       [dict(chisel, contour=True, contourName='Cone', soften=2)],
                       [dict(color, technique=technique, size=8.5)]]
    return result


def fixture(folder):
    render_groups(folder, groups())
    # Two nearly empty edge pixels meet at a sharp tip. A fixed half-pixel
    # fallback at that corner gives a visibly different Chisel highlight.
    ink = Image.new('RGB', (256, 256), '#149365')
    alpha = Image.new('L', (2048, 2048))
    draw = ImageDraw.Draw(alpha)
    draw.ellipse((244, 91, 1277, 1339), fill=255)
    draw.polygon([(137, 533), (1366, 1582), (1864, 500), (1517, 1878), (624, 1380)], fill=255)
    ink.putalpha(alpha.resize(ink.size, Image.Resampling.BOX))
    ink.save(folder/'aa.png')
    run(folder, [dict(op='add_layer', name='Ink'), dict(op='load', path='aa.png'),
                 dict(op='save', path='aa.psd')], background=0)
    cases = json.loads((folder/'ops.json').read_text())
    batch = []
    for group in groups():
        if not group[0].get('technique', '').startswith('chisel'):
            continue
        i = len(cases)
        ops = [dict(op='open', path='aa.psd')] + group
        cases.append((ops, dict(op='layer.setEffectsVisible')))
        batch += ops + [dict(op='save', path=f'{i}.{ext}') for ext in ('png', 'psd')]
    run(folder, batch)
    (folder/'ops.json').write_text(json.dumps(cases))


def compare(folder):
    def descriptor(path):
        item = PSDImage.open(path)[-1].tagged_blocks.get_data(b'lfx2')[b'ebbl']
        return ([item[k].enum for k in (b'bvlS', b'bvlT', b'bvlD', b'hglM', b'sdwM')],
                [bool(item[k]) for k in (b'uglg', b'useShape', b'antialiasGloss', b'useTexture')],
                [round(item[k].value, 3) for k in (b'blur', b'lagl', b'Lald', b'Sftn', b'srgR', b'hglO', b'sdwO')])
    count = 284
    for i in range(count):
        assert descriptor(folder/f'{i}.psd') == descriptor(folder/f'{i}.ref.psd'), i
    compare_overlays(folder, count, reduced_psd=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
