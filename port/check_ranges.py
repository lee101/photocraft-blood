"""Blend If: compare real PSD layers with the pinned PhotoCraft CPU renderer."""
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle

op = 'layer.layerStyle.blendingOptions'
cases = [
    [dict(channel='gray', thisLayer=[50, 200])],
    [dict(channel='gray', underlying=[40, 80, 140, 160])],
    [dict(channel='red', thisLayer=[10, 70, 150, 245], underlying=[54, 240])],
    [dict(channel='green', thisLayer=[50, 120, 112, 180])],
    [dict(channel='blue', underlying=[70, 73, 192, 205])],
    [dict(channel='gray', thisLayer=[10, 60, 120, 220]),
     dict(channel='red', underlying=[30, 64, 177, 201]),
     dict(channel='blue', thisLayer=[55, 96, 212, 255])],
    [dict(channel='red', thisLayer=[127, 127])],
    [],
]


def fixture(folder):
    for name, plane in [('bottom', 0), ('top', 1)]:
        data = bytearray()
        for d in range(256):
            for s in range(256):
                data.extend(((d, (d*113) % 256, 255-d), (s, (s*31+d) % 256, (s*73) % 256))[plane])
        Image.frombytes('RGB', (256, 256), bytes(data)).save(folder / (name + '.png'))
    ops = [dict(op='load', path='bottom.png'), dict(op='add_layer', name='Overlay'),
           dict(op='load', path='top.png')]
    for i, entries in enumerate(cases):
        ops += [dict(op=op, resetBlendIf=True, blendIf=entries,
                     channels=[not (i & bit) for bit in (1, 2, 4)]),
                dict(op='save', path=f'{i}.psd'), dict(op='save', path=f'{i}.png')]
    run(folder, ops)
    top = PSDImage.open(folder / '5.psd')[1]
    assert list(top.tagged_blocks.get_data(b'brst')) == [0, 2]
    assert top.low_level.blending_ranges.composite_ranges[0] == (10*256+60, 120*256+220)
    base = Image.open(folder / 'top.png')
    base.putalpha(Image.frombytes('L', base.size, bytes(range(256)) * 256))
    base.save(folder / 'shape.png')
    run(folder, [dict(op='load', path='bottom.png'), dict(op='add_layer', name='Overlay'),
                 dict(op='load', path='shape.png'), dict(op='set_blend_mode', value=1),
                 dict(op='add_layer', name='Clip'), dict(op='fill', color=0xffc08135),
                 dict(op='set_blend_mode', value=2), dict(op='set_clipping', value=1),
                 dict(op='select_layer', value=1), dict(op='save', path='8.psd'),
                 dict(op='save', path='8.png'), dict(op=op, blendClippedLayersAsGroup=False),
                 dict(op='save', path='9.psd'), dict(op='save', path='9.png')])


def compare(folder):
    assert (folder / '8.rgb').read_bytes() != (folder / '9.rgb').read_bytes()
    for i in range(len(cases) + 2):
        ref = Image.frombytes('RGB', (256, 256), (folder / f'{i}.rgb').read_bytes())
        out = Image.open(folder / f'{i}.png').convert('RGB')
        delta = max(hi for _, hi in ImageChops.difference(ref, out).getextrema())
        assert delta <= 1, (i, delta)
    print('PhotoCraft: Blend If, RGB exclusions and clipping, 10 x 65536 pixels within one level')
    run(folder, [dict(op='open', path='reply.psd'), dict(op='select_layer', value=1),
                 dict(op=op, blendIf=[dict(channel='green', thisLayer=[51, 221])]),
                 dict(op='save', path='edited.tif', tiff_layers=True, tiff_zip=True),
                 dict(op='open', path='edited.tif'), dict(op='save', path='edited.psd')])
    top = PSDImage.open(folder / 'edited.psd')[1]
    assert list(top.tagged_blocks.get_data(b'brst')) == [1]
    assert int(top.tagged_blocks.get_data(b'clbl')) == 0
    r = top.low_level.blending_ranges
    assert r.composite_ranges[0] == (10*256+60, 120*256+220)
    assert r.channel_ranges[0][1] == (30*256+64, 177*256+201)
    assert r.channel_ranges[1][0] == (51*257, 221*257)
    assert r.channel_ranges[2][1] == (9*256+25, 170*256+200)
    print('PSD -> PhotoCraft edits -> OpenShop edits -> layered TIFF -> PSD OK')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'ranges')
        compare(folder)
