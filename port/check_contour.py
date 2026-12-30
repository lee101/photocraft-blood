"""Compare live shadow contours and the separately reduced PSD/TIFF curves."""
import tempfile
from pathlib import Path

from psd_tools import PSDImage

from check_fx import oracle
from check_shadow import render_groups
from check_overlay import compare as compare_overlays

names = ['Linear', 'Cone', 'Cone - Inverted', 'Cove - Deep', 'Cove - Shallow',
         'Gaussian', 'Half Round', 'Ring', 'Ring - Double', 'Rolling Slope - Descending',
         'Rounded Steps', 'Sawtooth 1']


def fixture(folder):
    groups = []
    smooth = dict(name='Bend', points=[[0, 0], [.25, .62], [.55, .21], [.84, .87], [1, 1]])
    for kind in ('innerShadow', 'dropShadow'):
        base = dict(op='layer.layerStyle.'+kind, size=18, distance=7, useGlobalLight=False,
                    angle=-32, color='#c63428', blend='Normal', opacity=90)
        groups += [[dict(base, contour=c)] for c in names]
        groups += [[dict(base, contour=c)] for c in [
            smooth, dict(smooth, corners=[False, True, False, True]),
            dict(points=[[1, 1], [.4, .9], [0, 0], [.4, .1]]),
            dict(points=[[i/63, ((i*37) % 64)/63] for i in range(64)])]]
        aa = dict(base, contour='Gaussian', antiAlias=True)
        groups += [[aa], [dict(aa, size=1)], [dict(aa, **{'choke' if kind == 'innerShadow' else 'spread': 35})],
                   [dict(base, contour='Ring'), dict(aa, add=True)]]
    render_groups(folder, groups)


def compare(folder):
    def curves(path):
        fx = PSDImage.open(path)[-1].tagged_blocks.get_data(b'lfx2')
        result = []
        for key, multi in [(b'IrSh', b'innerShadowMulti'), (b'DrSh', b'dropShadowMulti')]:
            for item in fx.get(multi) or ([fx[key]] if key in fx else []):
                curve = item[b'TrnS']
                points = [(round(p[b'Hrzn'].value, 4), round(p[b'Vrtc'].value, 4),
                           bool(p.get(b'Cnty', True))) for p in curve[b'Crv ']]
                assert 2 <= len(points) <= 16
                result.append((curve[b'Nm  '].value.rstrip('\x00'), bool(item[b'AntA']), points))
        assert result
        return result
    for i in range(120):
        assert curves(folder/f'{i}.psd') == curves(folder/f'{i}.ref.psd'), i
    compare_overlays(folder, 120, reduced_psd=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
