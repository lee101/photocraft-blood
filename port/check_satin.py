"""Pinned engine-core Satin, including the separate PSD reduction."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage

from check_contour import names
from check_fx import oracle
from check_overlay import compare as compare_overlays
from check_shadow import render_groups


def fixture(folder):
    style = 'layer.layerStyle.'
    satin = dict(op=style+'satin')
    base = dict(satin, size=15, distance=16, angle=33, opacity=89, color='#8433e1', blend='Normal')
    groups = [[dict(base, contour=name)] for name in names]
    groups += [[satin], [dict(base, invert=False)], [dict(base, size=1)], [dict(base, size=0)],
               [dict(base, size=4.5, distance=9.5, angle=-75)], [dict(base, distance=0)],
               [dict(base, distance=450, size=280, angle=390)], [dict(base, contour='Ring', antiAlias=False)],
               [dict(base, contour='Gaussian', invert=False, antiAlias=False)],
               [dict(base, contour=dict(points=[[0, 0], [.4, .8], [.65, .6], [1, 1]]))],
               [dict(op=style+'colorOverlay', color='#224eb7'), base, dict(op=style+'innerShadow')],
               [base, dict(satin, invert=False), dict(op=style+'stroke', position='center', size=7)]]
    render_groups(folder, groups)


def compare(folder):
    def descriptor(path):
        item = PSDImage.open(path)[-1].tagged_blocks.get_data(b'lfx2')[b'ChFX']
        curve = item[b'MpgS']
        return (bool(item[b'Invr']), bool(item[b'AntA']), curve[b'Nm  '].value.rstrip('\x00'),
                len(curve[b'Crv ']), *(item[k].value for k in (b'lagl', b'blur', b'Dstn')))
    for i in range(72):
        assert descriptor(folder/f'{i}.psd') == descriptor(folder/f'{i}.ref.psd'), i
    compare_overlays(folder, 72, reduced_psd=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'overlay', 'engine-core')
        compare(folder)
