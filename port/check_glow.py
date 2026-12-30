"""Pinned PhotoCraft Inner Glow and Outer Glow, live and after PSD reduction."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage

from check_fx import oracle
from check_overlay import compare as compare_overlays
from check_shadow import render_groups


def fixture(folder):
    style = 'layer.layerStyle.'
    groups = []
    for kind in ('innerGlow', 'outerGlow'):
        inner = kind == 'innerGlow'
        spread = 'choke' if inner else 'spread'
        glow = dict(op=style+kind)
        base = dict(glow, size=10, color='#e87e35', opacity=100, blend='Normal')
        precise = dict(base, technique='precise')
        gradient = dict(base, stops=[[0, '#17b7ef'], [.4, '#fed21b'], [1, '#8343ed']])
        groups += [[glow], [base], [dict(base, size=0)], [dict(base, size=1)], [dict(base, size=8.5)],
                   [dict(base, **{spread: 30})], [dict(base, **{spread: 90})],
                   [dict(base, range=1)], [dict(base, range=79)], [dict(base, noise=23)],
                   [dict(base, contour='Gaussian', antiAlias=True)], [dict(base, contour='Ring')],
                   [dict(base, contour='Cone - Inverted')], [precise], [dict(precise, size=5)],
                   [dict(precise, range=75, **{spread: 39})], [dict(precise, contour='Ring')],
                   [gradient], [dict(gradient, jitter=28)], [dict(gradient, technique='precise')],
                   [dict(gradient, opacityStops=[[0, 100], [.5, 50], [1, 0]])],
                   [dict(base, source='center') if inner else dict(base, size=2, range=22)],
                   [dict(precise, source='center') if inner else dict(precise, size=1)],
                   [dict(base, source='center', noise=10) if inner else dict(base, contour='Cove - Deep')],
                   [glow, dict(base, opacity=47), dict(op=style+'dropShadow')],
                   [base, dict(op=style+'stroke', size=3, position='center'), dict(op=style+'satin')]]
    inside = dict(op=style+'innerGlow', size=14, opacity=64, blend='Normal', color='#f2cf67')
    outside = dict(op=style+'outerGlow', size=22, opacity=74, blend='Screen', color='#2076bb')
    ramp = dict(inside, stops=gradient['stops'], opacityStops=[[0, 94], [1, 0]])
    flat = dict(points=[[0, 1], [1, 1]])
    groups += [[inside, outside],
               [inside, outside, dict(op=style+'innerShadow'), dict(op=style+'dropShadow')],
               [inside, outside, dict(op=style+'patternOverlay', pattern='Bricks')],
               [ramp, gradient, dict(op=style+'gradientOverlay', style='radial')],
               [ramp, gradient, dict(op=style+'stroke', position='outside', size=5, color='#555555')],
               [dict(outside, contour=flat, size=2)],
               [dict(outside, contour=flat, size=20)],
               [dict(gradient, noise=29, spread=40)],
               [dict(ramp, jitter=50, source='center', technique='precise')],
               [dict(inside, antiAlias=True, contour='Gaussian', choke=25)],
               [dict(outside, antiAlias=True, contour='Gaussian', range=25)],
               [dict(inside, contour='Sawtooth 1', range=45), dict(outside, contour='Rolling Slope - Descending')]]
    render_groups(folder, groups)


def compare(folder):
    def descriptor(path):
        fx = PSDImage.open(path)[-1].tagged_blocks.get_data(b'lfx2')
        result = []
        for key in (b'IrGl', b'OrGl'):
            if key not in fx:
                continue
            item = fx[key]
            result.append((key, item[b'GlwT'].enum, item[b'glwS'].enum if key == b'IrGl' else None,
                           bool(item[b'AntA']), b'Grad' in item, item[b'TrnS'][b'Nm  '].value.rstrip('\x00'),
                           *(round(item[k].value, 3) for k in (b'blur', b'Ckmt', b'Nose', b'ShdN', b'Inpr'))))
        assert result
        return result
    for i in range(192):
        assert descriptor(folder/f'{i}.psd') == descriptor(folder/f'{i}.ref.psd'), i
    compare_overlays(folder, 192, reduced_psd=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
