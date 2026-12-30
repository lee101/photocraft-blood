"""Compare glyph contours, Work Path, live shape and edits after PSD exchange."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage
from psd_tools.psd.vector import Path as PSDPath

from check_fx import oracle
from check_layer_warp import run
from check_marquee import rect


EDIT = dict(op='shape.edit', fill='#e25919', move=[3, -4])


def cases():
    presets = ('arc arcLower arcUpper arch bulge shellLower shellUpper '
               'flag wave fish rise fisheye inflate squeeze twist').split()
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', font=font, text=text, size=42,
                             x=37.25, y=143.5, color=0xff285890), **params)
        yield [create('BLOOD')]
        yield [create('Café', italic=True)]
        yield [create('AVAR', orientation='vertical', x=123, y=27)]
        yield [create('gyp\nOverflow', box=[20, 30, 213, 33])]
        yield [create('8Оа.', antialias='none')]
        yield [create('O\nB', y=85, size=56)]
        yield [create('B8O 01234\nO8B 56789\nB8O 01234', size=28, y=65)]
        for j, style in enumerate(presets):
            yield [create('B8O'), dict(op='type.warpText', style=style,
                   bend=-39 if j % 2 else 36, horizontalDistortion=6, verticalDistortion=-11,
                   orientation='vertical' if j % 3 == 1 else 'horizontal')]


def fixture(folder):
    names = []
    reports = []
    for i, steps in enumerate(cases()):
        src = f'source{i}'
        names.append(src)
        run(folder, steps + [dict(op='save', path=src+'.psd')])
        out = run(folder, [dict(op='open', path=src+'.psd'), rect(25, 30, 120, 145),
                           dict(op='type.createWorkPath'), dict(op='type.convertToShape'),
                           dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd'),
                           EDIT, dict(op='save', path=f'{i}.edit.png')])
        work, shape = [v for v in out if 'subpaths' in v]
        assert shape.pop('layers') == [shape.pop('layer')]
        reports.append([work, shape])
    (folder/'cases.json').write_text(json.dumps(names))
    (folder/'reports.json').write_text(json.dumps(reports))


def paths(file):
    doc = PSDImage.open(file)
    assert len(doc) == 2 and doc[-1].kind == 'shape'
    work = PSDPath.frombytes(doc.image_resources.get_data(1025))
    return [p for p in work if hasattr(p, 'operation')], doc[-1].vector_mask.paths


def compare(folder):
    reports = json.loads((folder/'reports.json').read_text())
    knots = 0
    exact = 0
    for i, reply in enumerate(reports):
        assert reply == json.loads((folder/f'{i}.reply').read_text()), (i, reply)
        work, shape = paths(folder/f'{i}.psd')
        ref, other = paths(folder/f'{i}.ref.psd')
        assert len(work) == len(shape) == len(ref) == len(other) == reply[0]['subpaths']
        for j, group in enumerate(zip(work, shape, ref, other)):
            a = group[0]
            knots += len(a)
            for b in group[1:]:
                assert a.is_closed() and b.is_closed() and a.operation == b.operation
                assert len(a) == len(b), (i, j, len(a), len(b))
                for k, (u, v) in enumerate(zip(a, b)):
                    assert u.tobytes() == v.tobytes(), (i, j, k, u.anchor, v.anchor)
        run(folder, [dict(op='open', path=f'{i}.ref.psd'), EDIT, dict(op='save', path=f'{i}.import.png')])

        def img(name):
            p = folder/f'{i}.{name}'
            if name.endswith('rgba'):
                return Image.frombytes('RGBA', (256, 256), p.read_bytes())
            return Image.frombytes('RGBA', (256, 256), Image.open(p).convert('RGBa').tobytes())

        for left, right in [('png', 'live.rgba'), ('edit.png', 'edit.rgba'),
                            ('import.png', 'edit.rgba'), ('edit.png', 'blood.rgba')]:
            peak = max(hi for _, hi in ImageChops.difference(img(left), img(right)).getextrema())
            assert peak <= 1, (i, left, right, peak)
            exact += peak == 0
    print(f'PhotoCraft: {len(reports)} work path/shape pairs, {knots} knots, '
          f'{exact}/{4*len(reports)} exact RGBA comparisons (tolerance 1)')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_path', 'engine-core')
        compare(folder)
