"""Drop Shadow and Inner Shadow: compare both editors' pixels, editable effects and shadow settings."""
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
    toggle = dict(op='layer.setEffectsVisible')
    groups = []
    for kind in ('dropShadow', 'innerShadow'):
        shadow = dict(op=style+kind)
        base = dict(shadow, angle=32, useGlobalLight=False, color='#bc2542',
                    distance=13, size=9, opacity=72, blend='Normal')
        spread = 'spread' if kind == 'dropShadow' else 'choke'
        groups += [[shadow], [base], [dict(base, distance=0, size=1)], [dict(base, size=0)],
                   [dict(base, size=5.5, distance=4.75, angle=-58)],
                   [dict(base, size=22, **{spread: 24})], [dict(base, **{spread: 100})],
                   [dict(base, noise=33)], [dict(base, blend='Multiply')], [dict(base, distance=450)],
                   [base, dict(base, add=True, angle=-118, color='#1456d7')]]
    groups += [[dict(op=style+'dropShadow', knocksOut=False, size=0, distance=0)],
               [dict(op=style+'colorOverlay', color='#40b097'), base, dict(op=style+'dropShadow')],
               [dict(op=style+'stroke', position='outside', size=4), dict(op=style+'dropShadow')],
               [dict(op=style+'dropShadow'), dict(op=style+'innerShadow'), dict(toggle, index=0)]]
    light = dict(op=style+'globalLight', angle=-60, altitude=62)
    groups += [[light, dict(op=style+'dropShadow', distance=17)],
               [dict(light, angle=400), dict(op=style+'innerShadow', distance=24)],
               [dict(op=style+'replace', globalLight={'angle': 90}, effects=[
                   dict(kind='innerShadow', params={'distance': 12}),
                   dict(kind='dropShadow', params={'size': 12})])]]
    render_groups(folder, groups)


def render_groups(folder, groups):
    toggle = dict(op="layer.setEffectsVisible")
    cases = []
    for name in ('bare', 'paper', 'zero'):
        mask = Image.new('L', (256, 256))
        draw = ImageDraw.Draw(mask)
        draw.ellipse((46, 45, 167, 173), fill=255)
        draw.rectangle((92, 69, 212, 211), fill=255)
        draw.ellipse((65, 68, 102, 114), fill=0)
        draw.rectangle((0, 200, 36, 255), fill=255)
        if name != 'bare':
            draw.rectangle((103, 132, 161, 175), fill=128)
            draw.line((92, 212, 211, 212), fill=85)
            draw.ellipse((195, 27, 212, 49), fill=9)
        ink = Image.new('RGB', mask.size, '#42b4d1')
        ink.putalpha(mask)
        ink.save(folder/'ink.png')
        prep = [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png')]
        if name == 'zero':
            prep.append(dict(op='set_fill_opacity', value=0))
        run(folder, prep+[dict(op='save', path=name+'.psd')], background=0xff7841a9 if name == 'paper' else 0)
        start = dict(op='open', path=name+'.psd')
        batch = []
        for group in groups:
            i = len(cases)
            cases.append(([start]+group, dict(toggle, index=0) if i % 2 else toggle))
            batch += [start]+group+[dict(op='save', path=f'{i}.{ext}') for ext in ('png', 'psd')]
        run(folder, batch)
    (folder/'ops.json').write_text(json.dumps(cases))


def compare(folder):
    def fields(path):
        file = PSDImage.open(path)
        fx = file[-1].tagged_blocks.get_data(b'lfx2')
        result = []
        for key, multi in [(b'IrSh', b'innerShadowMulti'), (b'DrSh', b'dropShadowMulti')]:
            for item in fx.get(multi) or ([fx[key]] if key in fx else []):
                result.append((key, bool(item[b'uglg']), bool(item[b'AntA']), bool(item.get(b'layerConceals')),
                               *(round(item[k].value, 3) for k in (b'lagl', b'Dstn', b'Ckmt', b'blur', b'Nose'))))
        assert result
        return (file.image_resources.get_data(1037, 120), file.image_resources.get_data(1049, 30), result)

    for i in range(87):
        assert fields(folder/f'{i}.psd') == fields(folder/f'{i}.ref.psd'), i
    compare_overlays(folder, 87)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
