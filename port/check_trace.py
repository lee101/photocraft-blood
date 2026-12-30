"""Compare Make Work Path against PhotoCraft, starting with identical GRAY8 selections."""
import json
from pathlib import Path
import struct
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_vector import curve, rect


def box(x, y, w, h, mode=0, oval=False):
    return dict(op='select_ellipse' if oval else 'select_rect',
                x0=x, y0=y, x1=x+w-1, y1=y+h-1, value=mode)


def soft(feather):
    return [dict(op='path.set', name='Soft', path=dict(subpaths=[curve, dict(knots=rect, op='subtract')])),
            dict(op='path.toSelection', name='Soft', feather=feather)]


cases = [
    ([box(0, 0, 256, 256)], 2),
    ([box(18, 21, 100, 160)], 0.5),
    ([box(15, 20, 52, 52), box(67, 72, 34, 45, 1)], 2),
    ([box(5, 5, 174, 174), box(24, 26, 30, 30, 2), box(54, 56, 63, 45, 2)], 3),
    ([box(16, 121, 150, 1), box(97, 35, 1, 177, 1)], 1),
    ([box(28, 32, 165, 163, oval=True), box(53, 58, 110, 100, 2, True)], 2),
    ([box(2, 3, 249, 245, oval=True), box(32, 64, 116, 62, 2), box(44, 80, 30, 21, 1)], 0.5),
    ([box(4, 96, 50, 50), box(54, 46, 50, 50, 1)], 4),
    ([box(48, 33, 137, 186, oval=True)], 10),
    (soft(0), 2),
    (soft(3.25), 1.25),
    (soft(16), 6),
]


def fixture(folder):
    Image.new('RGBA', (256, 256), '#4695e8').save(folder/'source.png')
    (folder/'tolerance.json').write_text(json.dumps([tol for _, tol in cases]))
    ops = [dict(op='add_layer', name='Ink'), dict(op='load', path='source.png'),
           dict(op='save', path='input.psd')]
    for i, (selection, tol) in enumerate(cases):
        ops += [dict(op='open', path='input.psd')] + selection + [
            dict(op='select.toWorkPath', tolerance=tol),
            dict(op='layer.layerMask.revealSelection'), dict(op='save', path=f'{i}.psd'),
            dict(op='open', path=f'{i}.psd'),
            dict(op='layer.layerMask.delete'), dict(op='path.toSelection'),
            dict(op='layer.layerMask.revealSelection'), dict(op='save', path=f'{i}.png')]
    run(folder, ops, background=0)


def records(file, key=1025):
    data = PSDImage.open(file).image_resources[key].data
    assert len(data) % 26 == 0
    for i in range(0, len(data), 26):
        record = data[i:i+26]
        kind, = struct.unpack_from('>H', record)
        if kind in (0, 3):
            yield struct.unpack_from('>HHh', record)
        elif kind in (1, 2, 4, 5):
            yield struct.unpack('>H6i', record)


def compare(folder):
    count = 0
    for i in range(len(cases)):
        actual = list(records(folder/f'{i}.psd'))
        ref = list(records(folder/f'{i}.ref.psd'))
        assert len(actual) == len(ref), (i, len(actual), len(ref))
        for a, b in zip(actual, ref):
            if a[0] in (0, 3):
                assert a == b, (i, a, b)
            else:
                assert a[0] == b[0] and max(abs(x-y) for x, y in zip(a, b)) <= 1, (i, a, b)
                count += 1
        alpha = Image.open(folder/f'{i}.png').convert('RGBA').getchannel('A')
        target = Image.frombytes('L', alpha.size, (folder/f'{i}.alpha').read_bytes())
        diff = ImageChops.difference(alpha, target).getextrema()[1]
        assert diff <= 1, (i, diff)
    run(folder, [dict(op='open', path='5.ref.psd'),
                 dict(op='path.transform', translateX=3, translateY=-2),
                 dict(op='path.rename', to='Traced'),
                 dict(op='save', path='edit.tif', tiff_layers=True, tiff_zip=True),
                 dict(op='open', path='edit.tif'), dict(op='save', path='edit.psd')])
    expected = []
    for record in records(folder/'5.ref.psd'):
        if record[0] in (0, 3):
            expected.append(record)
        else:
            expected.append((record[0], *(x+delta*65536 for x, delta in zip(record[1:], [-2, 3]*3))))
    assert list(records(folder/'edit.psd', 2000)) == expected
    print(f'PhotoCraft: {len(cases)} selections, {count} knots within one PSD coordinate unit; reloaded coverage within one byte; PSD to edited TIFF to PSD exact')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'trace', 'engine-core')
        compare(folder)
