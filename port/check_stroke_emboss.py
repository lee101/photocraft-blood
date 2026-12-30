"""Compare Stroke Emboss geometry, coverage and PSD object order with PhotoCraft."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage

from check_fx import oracle
from check_overlay import compare as compare_overlays
from check_shadow import render_groups


def fixture(folder):
    bevel = dict(op='layer.layerStyle.bevelEmboss', style='stroke')
    base = dict(op='layer.layerStyle.stroke', size=7, color='#d77718')
    groups = [[bevel]]
    for pos in ('inside', 'center', 'outside'):
        st = dict(base, position=pos)
        groups += [[dict(st, opacity=0), bevel], [dict(st, enabled=False), bevel],
                   [dict(st, fillType='pattern', pattern='Weave'), bevel],
                   [bevel, st], [st, dict(bevel, technique='chiselHard')],
                   [st, dict(bevel, technique='chiselSoft', direction='down')],
                   [dict(st, size=3.5, opacity=55), bevel],
                   [dict(st, size=25), dict(bevel, size=15, soften=2)],
                   [dict(st, fillType='gradient', stops=[[0, '#ff0987'], [1, '#20ab09']]), bevel],
                   [st, dict(base, add=True, position='outside', size=12, opacity=75), bevel],
                   [dict(st, opacity=35), dict(bevel, depth=220, glossContour='Ring')]]
    render_groups(folder, groups)


def compare(folder):
    for i in range(102):
        for suffix in ('.psd', '.ref.psd'):
            fx = PSDImage.open(folder/f'{i}{suffix}')[-1].tagged_blocks.get_data(b'lfx2')
            assert fx[b'ebbl'][b'bvlS'].enum == b'strokeEmboss'
    compare_overlays(folder, 102, reduced_psd=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
