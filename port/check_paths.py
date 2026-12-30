"""Paths panel and Make Selection against the pinned engine and PSD reader."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_vector import curve, rect

base = [dict(op='path.set', path=dict(subpaths=[curve])),
        dict(op='path.rename', to='Outer'),
        dict(op='path.set', name='Outer', append='subtract', path=dict(subpaths=[dict(knots=rect)])),
        dict(op='path.clippingPath.set', name='Outer', flatness=3.125),
        dict(op='path.rename', name='Outer', to='Découpe'),
        dict(op='path.set', path=dict(subpaths=[dict(knots=rect)])),
        dict(op='path.transform', matrix=[1, 0, 0, 1, -15, 42]),
        dict(op='path.transform', name='Découpe', anchors=[[0, 1]], translateX=4, translateY=8),
        dict(op='path.set', name='Open', path=dict(subpaths=[dict(knots=rect, closed=False)])),
        dict(op='path.transform', name='Open', scaleX=0.75, scaleY=1.25),
        dict(op='path.set', name='Quad', path=dict(subpaths=[dict(knots=[[0, 0], [64, 0], [64, 64], [0, 64]])])),
        dict(op='path.transform', name='Quad', quad=[[10, 12], [138, 12], [160, 76], [32, 76]])]
select = dict(op='path.toSelection', name='Découpe')
groups = [[select], [dict(select, antiAlias=False)], [dict(select, feather=0.5)],
          [dict(select, feather=5.25)], [dict(select, feather=24)],
          [dict(select, subpaths=[1])]]
for mode in ['addToSelection', 'subtractFromSelection', 'intersectWithSelection']:
    groups.append([select, dict(op='path.'+mode, feather=2.25)])
cases = []
for group in groups:
    cases += group + [dict(op='layer.layerMask.revealSelection'), dict(op='layer.layerMask.delete')]
cases += [dict(op='path.fill', name='Découpe', color='#f46217', opacity=62.5),
          dict(op='path.fill', contents='white', feather=3.25),
          dict(op='path.toSelection', name='Découpe', feather=2.25),
          dict(op='path.fill', color='#388256', mode='multiply', antiAlias=False),
          dict(op='layer.vectorMask.fromPath', name='Découpe'),
          dict(op='path.transform', name='layer', translateX=-4, translateY=14),
          dict(op='layer.vectorMask.currentPath', hide=True),
          dict(op='path.delete', name='Open'), dict(op='path.delete', name='Quad')]


def fixture(folder):
    Image.new('RGBA', (256, 256), '#4194ed').save(folder/'source.png')
    ops = [dict(op='add_layer', name='Overlay'), dict(op='load', path='source.png'),
           dict(op='save', path='input.psd')] + base + [dict(op='save', path='paths.psd')]
    (folder/'ops.json').write_text(json.dumps([base, cases]))
    for i, cmd in enumerate(cases):
        ops.append(cmd)
        if cmd['op'] == 'path.fill':
            ops.append(dict(op='save', path=f'fill-{i}.psd'))
        if snapshot(cmd):
            ops.append(dict(op='save', path=f'{i}.png'))
    ops.append(dict(op='save', path='final.psd'))
    run(folder, ops, background=0)


def snapshot(cmd):
    return cmd['op'] in ('layer.layerMask.revealSelection', 'layer.vectorMask.fromPath',
                         'layer.vectorMask.currentPath', 'path.transform')


def compare(folder):
    for i, cmd in enumerate(cases):
        if cmd['op'] == 'path.fill':
            actual = PSDImage.open(folder/f'fill-{i}.psd')[1].topil().convert('RGBA')
            ref = Image.frombytes('RGBA', actual.size, (folder/f'{i}.rgba').read_bytes())
            delta = max(v for _, v in ImageChops.difference(actual, ref).getextrema())
            assert delta <= 1, (i, delta)
        if not snapshot(cmd):
            continue
        alpha = Image.open(folder/f'{i}.png').convert('RGBA').getchannel('A')
        ref = Image.frombytes('L', alpha.size, (folder/f'{i}.alpha').read_bytes())
        delta = ImageChops.difference(alpha, ref).getextrema()[1]
        assert delta <= 1, (i, delta)
    print('PhotoCraft: nine path selections and three vector masks within one alpha level; three layer fills within one RGBA level')
    run(folder, [dict(op='open', path='reply.psd'),
                 dict(op='path.rename', name='Découpe', to='Frame'),
                 dict(op='save', path='edit.tif', tiff_layers=True, tiff_zip=True),
                 dict(op='open', path='edit.tif'), dict(op='save', path='edit.psd'),
                 dict(op='path.delete', name='Frame'), dict(op='save', path='deleted.psd')])
    original, edited, deleted = [PSDImage.open(folder/f'{n}.psd').image_resources
                                 for n in ('reply', 'edit', 'deleted')]
    assert edited[2000].name == 'Frame'
    for key in [1025, 2000]:
        assert original[key].data == edited[key].data
    assert b'\x05Frame\x00\x03\x20\x00' in (folder/'edit.psd').read_bytes()
    assert 2999 in edited and 2999 not in deleted and 2000 not in deleted and 1025 in deleted
    print('PhotoCraft PSD -> rename -> layered ZIP TIFF -> PSD retained paths and clipping flatness')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'paths', 'engine-core')
        compare(folder)
