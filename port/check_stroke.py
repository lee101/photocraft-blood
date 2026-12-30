"""Compare path strokes on independent RGB8 layers against pinned PhotoCraft."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_vector import curve, rect

line = dict(knots=[[12, 50], [105, 89], [30, 208], [221, 210]], closed=False)
closed = dict(knots=rect)
cases = []


def add(parts, tool='brush', clip=False, **kwargs):
    ops = [dict(op='path.set', name='Ink', path=dict(subpaths=parts))]
    if clip:
        ops += [dict(op='path.set', path=dict(subpaths=[closed])),
                dict(op='path.toSelection', feather=3.25)]
    ops += [dict(op='path.stroke', name='Ink', tool=tool, color='#f34462', **kwargs)]
    cases.append(ops)


for size in [1, 2, 3, 4, 9, 15, 38]:
    add([line], 'pencil', size=size)
for size in [1, 2, 5, 6, 17, 24.5]:
    add([line], size=size, opacity=70)
add([curve])
add([line], 'pencil', size=4, simulatePressure=True)
add([curve, closed, line], 'pencil', size=7, opacity=40)
add([dict(curve, closed=False)], size=30, hardness=0.23)
add([curve, closed], subpaths=[0], hardness=0, size=44, opacity=63, clip=True)
add([line, closed], 'eraser', size=11, opacity=80)
add([curve], 'eraser', size=29, hardness=0.3, clip=True)
add([line], 'brush', size=48, hardness=0.65, simulatePressure=True)
add([dict(knots=[[-80, -23], [277, 250]], closed=False)], size=14)
for tool in ['brush', 'pencil', 'eraser']:
    add([curve], tool, size=13, opacity=63, target='mask')
    cases[-1].insert(0, dict(op='layer.layerMask.' + ('hideAll' if tool == 'eraser' else 'revealAll')))
    add([line], tool, size=4, opacity=100, target='mask')
    cases[-1].insert(0, dict(op='layer.layerMask.' + ('hideAll' if tool == 'eraser' else 'revealAll')))
for size in [0.5, 1, 2, 7, 12, 35]:
    add([dict(knots=[[15.1, 32.9], [174.99, 61.75], [38.2, 114.9], [212.4, 197.3]], closed=False)],
        'pencil', size=size, opacity=65)
for tool in ['brush', 'pencil', 'eraser']:
    add([curve, line], tool, size=12, opacity=53)
    cases[-1].insert(1, dict(op='path.stroke', name='Ink', tool='eraser', size=22, opacity=76))
add([curve], size=0.5)
add([line], size=1, hardness=0)
add([line], size=4, hardness=0.4, opacity=33, target='mask', clip=True)
cases[-1].insert(0, dict(op='layer.layerMask.revealAll'))


def fixture(folder):
    Image.new('RGBA', (256, 256), '#4194ed').save(folder/'source.png')
    ops = [dict(op='add_layer', name='Overlay'), dict(op='load', path='source.png'),
           dict(op='save', path='input.psd')]
    (folder/'ops.json').write_text(json.dumps(cases))
    run(folder, ops, background=0)


def canvas_mask(layer,size):
    # A PSD can store only the non-default rectangle, in document coordinates.
    mask = layer.mask
    assert mask is not None
    canvas = Image.new('L',size,mask.background_color)
    canvas.paste(mask.topil(),mask.bbox)
    return canvas


def compare(folder):
    ops = []
    for i, commands in enumerate(cases):
        ops += [dict(op='open', path='input.psd')] + commands + [dict(op='save', path=f'{i}.psd')]
    run(folder, ops, background=0)
    failed = []
    for i in range(len(cases)):
        doc = PSDImage.open(folder/f'{i}.psd')
        layer = doc[1]
        actual = layer.topil().convert('RGBA')
        assert actual.size == doc.size
        target = Image.frombytes('RGBA', doc.size, (folder/f'{i}.rgba').read_bytes())
        diff = ImageChops.difference(actual, target)
        errors = [m for _, m in diff.getextrema()]
        if max(errors) > 1:
            failed.append((i, errors))
        if cases[i][-1].get('target') == 'mask':
            mask = Image.frombytes('L', doc.size, (folder/f'{i}.mask').read_bytes())
            diff = ImageChops.difference(mask, canvas_mask(layer,doc.size)).getextrema()[1]
            if diff > 1:
                failed.append((i, 'mask', diff))
    assert not failed, failed
    run(folder, [dict(op='open', path=f'{len(cases)-1}.psd'),
                 dict(op='save', path='ink.tif', tiff_layers=True, tiff_zip=True),
                 dict(op='open', path='ink.tif'), dict(op='save', path='ink.psd')])
    original = PSDImage.open(folder/f'{len(cases)-1}.psd')
    returned = PSDImage.open(folder/'ink.psd')
    assert original.image_resources[2000].data == returned.image_resources[2000].data
    assert original[1].topil().tobytes() == returned[1].topil().tobytes()
    assert original.size == returned.size
    assert canvas_mask(original[1],original.size).tobytes() == canvas_mask(returned[1],returned.size).tobytes()
    print(f'PhotoCraft: {len(cases)} path stroke layer grids within one RGBA level; TIFF path, mask and pixels exact')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'stroke', 'engine-paint')
        compare(folder)
