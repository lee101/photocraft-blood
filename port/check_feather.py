"""Differential pixel-mask properties test with the pinned PhotoCraft engine."""
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle

edit = 'layer.layerMask.edit'
cases = [(0, 0), (37.5, 0), (100, 0.25), (100, 1), (100, 3.5),
         (80, 17.25), (100, 128), (100, 1000)]


def fixture(folder):
    image = Image.new('RGBA', (256, 256), '#4194ed')
    # A high-contrast corner, a single-pixel line, noise and a fractional ramp.
    image.putalpha(Image.frombytes('L', image.size, bytes(
        (255 if x == 200 or x < 79 else 0) if y < 90 else
        ((x*33 + y*97) % 256 if x < 130 else y)
        for y in range(256) for x in range(256))))
    image.save(folder / 'source.png')
    ops = [dict(op='load', path='source.png'), dict(op='layer.layerMask.fromTransparency'),
           dict(op='save', path='input.psd')]
    for i, (density, feather) in enumerate(cases):
        ops += [dict(op=edit, density=density, feather=feather),
                dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd')]
    ops += [dict(op=edit, density=62, feather=2.5),
            dict(op='layer.layerMask.enabled', enabled=False),
            dict(op='layer.layerMask.apply'), dict(op='save', path='baked.png')]
    image.putalpha(Image.frombytes('L', image.size, bytes(range(256))*256))
    image.save(folder / 'alpha.png')
    ops += [dict(op='open', path='input.psd'), dict(op='load', path='alpha.png'),
            dict(op='save', path='fractional.psd'), dict(op=edit, density=48.3, feather=3.25),
            dict(op='save', path='partial.png'), dict(op='layer.layerMask.apply'),
            dict(op='save', path='partial-apply.png')]
    run(folder, ops, background=0)


def compare(folder):
    original = Image.open(folder / 'source.png').getchannel('A').tobytes()
    for name in [str(i) for i in range(len(cases))] + ['baked', 'partial', 'partial-apply']:
        alpha = Image.open(folder / (name+'.png')).convert('RGBA').getchannel('A')
        ref = Image.frombytes('L', alpha.size, (folder / (name+'.alpha')).read_bytes())
        delta = ImageChops.difference(alpha, ref).getextrema()[1]
        assert delta <= 1, (name, delta)
        if name.isdigit():
            assert PSDImage.open(folder / (name+'.psd'))[0].mask.topil().tobytes() == original
    before, after = [Image.open(folder / (name+'.png')).convert('RGBA').getchannel('A')
                     for name in ('partial', 'partial-apply')]
    assert before.tobytes() == after.tobytes()
    print('PhotoCraft: 11 density/feather and Apply grids within one alpha level; raw masks unchanged')
    run(folder, [dict(op='open', path='reply.psd'), dict(op=edit, density=80),
                 dict(op='save', path='edit.tif', tiff_layers=True, tiff_zip=True),
                 dict(op='open', path='edit.tif'), dict(op='save', path='edit.psd'),
                 dict(op='layer.layerMask.reset'), dict(op='save', path='white.psd')])
    for name in ('edit', 'white'):
        mask = PSDImage.open(folder / (name+'.psd'))[0].mask
        assert mask.parameters.user_mask_density == 204
        assert mask.parameters.user_mask_feather == 9.25
        assert mask.topil().tobytes() == (original if name == 'edit' else b'\xff'*65536)
    print('PhotoCraft PSD -> density edit -> layered ZIP TIFF -> PSD -> Reset retained properties')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'feather', 'engine-core')
        compare(folder)
