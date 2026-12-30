"""Compare layer and mask data with commands executed by pinned PhotoCraft."""
import tempfile
from pathlib import Path

from PIL import Image
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle


def fixture(folder):
    for name in ('x', 'y'):
        im = Image.new('RGBA', (256, 256), '#54aeff')
        alpha = Image.frombytes('L', im.size, bytes(range(256))*256)
        im.putalpha(alpha if name == 'x' else alpha.transpose(Image.Transpose.TRANSPOSE))
        im.save(folder / (name+'.png'))
    ops = [dict(op='load', path='x.png'), dict(op='add_layer', name='Ramp'),
           dict(op='load', path='y.png'), dict(op='save', path='input.psd')]
    for step in steps:
        if step in ('hideSelection', 'revealSelection'):
            ops.append(dict(op='select_rect', x0=10, y0=17, x1=64, y1=106))
        if step == 'apply':
            ops.append(dict(op='select_layer', value=0))
        name = {'hideTop': 'hideAll', 'transfer': 'moveTo'}.get(step, step)
        op = dict(op='layer.layerMask.' + name)
        if step == 'moveTo':
            op.update(to=1, copy=True)
        elif step == 'transfer':
            op.update(layer=2, to=1)
        ops += [op, dict(op='save', path=step+'.psd'), dict(op='save', path=step+'.png')]
    run(folder, ops, background=0)


steps = ('fromTransparency', 'linked', 'enabled', 'moveTo', 'hideTop', 'apply', 'revealSelection',
         'hideSelection', 'revealAll', 'hideAll', 'delete', 'transfer')


def compare(folder):
    for step in steps:
        data = bytearray()
        for layer in PSDImage.open(folder / (step+'.psd')):
            data.extend(layer.topil().convert('RGBA').getchannel('A').tobytes())
            if layer.has_mask():
                flags = layer.mask.flags
                data.extend([1, not flags.mask_disabled, not flags.pos_relative_to_layer])
                data.extend(layer.mask.topil().tobytes())
            else:
                data.append(0)
        ref = (folder / (step+'.bin')).read_bytes()
        assert data == ref[:-65536], step
        alpha = Image.open(folder / (step+'.png')).convert('RGBA').getchannel('A').tobytes()
        assert alpha == ref[-65536:], (step, 'composited alpha')
    run(folder, [dict(op='open', path='reply.psd'), dict(op='select_layer', value=0),
                 dict(op='layer.layerMask.enabled'), dict(op='save', path='m.tif', tiff_layers=True),
                 dict(op='open', path='m.tif'), dict(op='save', path='roundtrip.psd')])
    a, b = PSDImage.open(folder / 'roundtrip.psd')
    assert not a.mask.disabled and b.mask.disabled
    for layer in (a, b):
        assert layer.mask.flags.pos_relative_to_layer
        assert layer.mask.topil().tobytes() == bytes(y for y in range(256) for _ in range(256))
    print(f'PhotoCraft engine: {len(steps)} steps matched layer and composite alpha, mask bytes and flags exactly')
    print('PhotoCraft PSD -> enable mask -> layered TIFF -> PSD retained both unlinked masks')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'masks', 'engine-core')
        compare(folder)
