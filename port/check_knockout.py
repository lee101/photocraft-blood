"""Compare editable RGB8 knockout stacks to PhotoCraft's actual CPU renderer."""
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle

options = 'layer.layerStyle.blendingOptions'
cases = ('transparent', 'protected', 'paint', 'shapeless', 'pass', 'isolated',
         'clips', 'separate', 'folder', 'nested')


def fixture(folder):
    shape = Image.new('RGBA', (256, 256), '#f8c284')
    shape.putalpha(Image.frombytes('L', shape.size, bytes(range(256))*256))
    shape.save(folder / 'shape.png')
    ground = b''.join(bytes((y, 255-y, y//2))*256 for y in range(256))
    Image.frombytes('RGB', shape.size, ground).save(folder / 'ground.png')
    for case in cases:
        commands = [dict(op='load', path='ground.png')]
        if case != 'transparent':
            commands.append(dict(op='set_locked', value=1))
        commands += [dict(op='add_layer', name='Above background'), dict(op='fill', color=0xffb3424e)]
        if case in ('pass', 'isolated', 'folder'):
            commands += [dict(op='add_group', name='Folder'),
                         dict(op='set_pass_through', value=int(case == 'pass'))]
        if case in ('pass', 'isolated', 'clips', 'separate'):
            commands += [dict(op='add_layer', name='Floor'), dict(op='fill', color=0xff2c8752)]
            if case in ('pass', 'isolated'):
                commands.append(dict(op='move_into_group', value=2))
            else:
                commands += [dict(op=options, blendClippedLayersAsGroup=case == 'clips'),
                             dict(op='add_layer', name='Clipped'), dict(op='fill', color=0xff4e246e),
                             dict(op='set_clipping', value=1)]
        if case == 'nested':
            for i in range(3):
                commands += [dict(op='add_group', name='Folder' if not i else f'Inner{i}'),
                             dict(op='set_pass_through', value=1),
                             dict(op=options, knockout='shallow')]
                if i:
                    commands.append(dict(op='move_into_group', value=i+1))
        commands += [dict(op='add_layer', name='Shape'), dict(op='load', path='shape.png')]
        if case == 'nested':
            commands.append(dict(op='move_into_group', value=4))
        if case in ('pass', 'isolated', 'folder'):
            commands.append(dict(op='move_into_group', value=2))
        if case in ('clips', 'separate'):
            commands.append(dict(op='set_clipping', value=1))
        if case in ('folder', 'nested'):
            commands.append(dict(op='select_layer', value=2))
        for kind in ['shallow', 'deep']:
            name = f'{case}-{kind}'
            commands += [dict(op=options, knockout=kind, fillOpacity=43 if case == 'paint' else 0,
                              opacity=60 if case in ('paint', 'shapeless') else 100,
                              transparencyShapesLayer=case != 'shapeless'),
                         dict(op='save', path=name+'.psd'), dict(op='save', path=name+'.png')]
        run(folder, commands)
    assert PSDImage.open(folder / 'paint-deep.psd')[2].tagged_blocks.get_data(b'knko') == 2


def compare(folder):
    errors = []
    for case in cases:
        for kind in ['shallow', 'deep']:
            name = f'{case}-{kind}'
            ref = Image.frombytes('RGBa', (256, 256), (folder / (name+'.rgba')).read_bytes())
            out = Image.open(folder / (name+'.png')).convert('RGBA').convert('RGBa')
            delta = max(hi for _, hi in ImageChops.difference(ref, out).getextrema())
            if delta > 1:
                errors.append((name, delta, ref.getpixel((255, 0)), out.getpixel((255, 0))))
    assert not errors, errors
    for name in ('pass', 'separate'):
        assert (folder / f'{name}-deep.rgba').read_bytes() != (folder / f'{name}-shallow.rgba').read_bytes()
    print(f'PhotoCraft: {2*len(cases)} shallow/deep knockout grids within one premultiplied RGBA level')
    run(folder, [dict(op='open', path='reply.psd'), dict(op='select_layer', value=2),
                 dict(op='set_opacity', value=40), dict(op='save', path='reply.tif', tiff_layers=True),
                 dict(op='open', path='reply.tif'), dict(op='save', path='result.psd')])
    psd = PSDImage.open(folder / 'result.psd')
    assert int(psd[2].tagged_blocks.get_data(b'knko')) == 1
    assert psd[2].opacity == 102 and psd[2].fill_opacity == 51
    assert int(psd[0].tagged_blocks.get_data(b'lspf')) & 5 == 5
    print('PSD -> PhotoCraft knockout edit -> OpenShop opacity edit -> layered TIFF -> PSD OK')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'knockout')
        compare(folder)
