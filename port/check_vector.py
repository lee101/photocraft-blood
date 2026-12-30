"""Compare vector masks with PhotoCraft's engine, PSD reader and CPU renderer."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle

edit = 'layer.vectorMask.edit'
curve = dict(knots=[dict(anchor=[12, 103], out=[-9, -20], smooth=True),
                    {'anchor': [227, 61], 'in': [142, 0]}, [185, 215], [46, 189]])
rect = [[66.25, 23.5], [212, 23.5], [212, 142], [66.25, 142]]
cases = [dict(op='layer.vectorMask.revealAll'), dict(op='layer.vectorMask.hideAll'),
         dict(op='layer.vectorMask.add', path=dict(subpaths=[dict(knots=rect)])),
         dict(op=edit, path=dict(subpaths=[curve]))]
for op in ['combine', 'intersect', 'exclude', 'subtract']:
    cases.append(dict(op=edit, path=dict(subpaths=[curve, dict(knots=rect, op=op)])))
cases += [dict(op=edit, enabled=False), dict(op=edit, enabled=True, invert=True, linked=False),
          dict(op=edit, density=80, feather=3.25), dict(op='layer.layerMask.hideAll'),
          dict(op='layer.layerMask.edit', density=45, feather=1.5),
          dict(op='layer.rasterize.vectorMask')]


def fixture(folder):
    Image.new('RGBA', (256, 256), '#4194ed').save(folder/'source.png')
    ops = [dict(op='add_layer', name='Overlay'), dict(op='load', path='source.png'),
           dict(op='save', path='input.psd')]
    (folder/'ops.json').write_text(json.dumps(cases))
    for i, cmd in enumerate(cases):
        ops += [cmd, dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd')]
    run(folder, ops, background=0)


def compare(folder):
    for i in range(len(cases)):
        alpha = Image.open(folder/f'{i}.png').convert('RGBA').getchannel('A')
        ref = Image.frombytes('L', alpha.size, (folder/f'{i}.alpha').read_bytes())
        delta = ImageChops.difference(alpha, ref).getextrema()[1]
        assert delta <= 1, (i, delta)
    print(f'PhotoCraft: {len(cases)} vector mask grids within one alpha level')
    run(folder, [dict(op='open', path='reply.psd'), dict(op=edit, density=60),
                 dict(op='save', path='edit.tif', tiff_layers=True, tiff_zip=True),
                 dict(op='open', path='edit.tif'), dict(op='save', path='edit.psd')])
    layer = PSDImage.open(folder/'edit.psd')[1]
    assert len(layer.vector_mask.paths) == 2 and layer.vector_mask.inverted
    assert layer.mask.parameters.vector_mask_density == 153
    assert layer.mask.parameters.vector_mask_feather == 3.25
    assert layer.mask.parameters.user_mask_feather == 1.5
    print('PhotoCraft PSD -> vector edit -> layered ZIP TIFF -> PSD retained both masks')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'vector', 'engine-core')
        compare(folder)
