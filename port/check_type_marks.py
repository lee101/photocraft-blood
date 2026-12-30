"""Compare character decorations, Work Path, live shape and edits after PSD exchange."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from check_fx import oracle
from check_layer_warp import run
from check_type_path import paths


EDIT = dict(op='type.edit', antialias='sharp')


def style(**keys):
    return dict(op='type.setStyle', **keys)


def cases():
    under = style(underline=True)
    strike = style(strikethrough=True)
    mixed = [style(range=[3, 0], underline=True), style(range=[1, 6], strikethrough=True)]
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', font=font, text=text, size=42,
                             x=37.25, y=143.5, color=0xff285890), **params)
        yield [create('gyp'), under]
        yield [create('BLOOD'), strike]
        yield [create('Café', italic=True), *mixed]
        yield [create('AVAR', orientation='vertical', x=123, y=27), *mixed]
        yield [create('gyp\nOverflow', box=[20, 30, 213, 33]), under, strike]
        yield [create('8Оа.', antialias='none'), *mixed]
        yield [create('O\nB', y=85, size=56), under, strike]
        yield [create('Café'), *mixed, dict(op='type.edit', text='CaBfé')]
        yield [create('Café'), *mixed, dict(op='type.edit', text='Cé')]
        yield [create('Café'), *mixed, dict(op='type.edit', replace=dict(start=1, end=1, text='ü'))]
        yield [create('CaОé'), *mixed, dict(op='type.edit', replace=dict(start=2, end=4, text='g'))]
        yield [create('Café'), dict(op='type.edit', runs=[
            dict(start=0, end=3, underline=True), dict(start=2, end=4, strikethrough=True)])]
        yield [create('AB cd', size=13), under, style(range=[2, 4], underline=False)]
        for name in ('arc', 'flag', 'twist'):
            yield [create('B8O'), *mixed, dict(op='type.warpText', style=name, bend=37)]
        faces = [style(range=[1, 3], font='Inter-SemiBold'),
                 style(range=[2, 4], font='JetBrainsMono-Regular')]
        slant = style(range=[1, 4], fauxItalic=True)
        yield [create('BLOOD'), *faces]
        yield [create('Café'), slant]
        yield [create('Café'), *faces, slant, *mixed]
        yield [create('AVAVA'), *faces, under]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create('B8O'), *faces, slant, dict(op='type.warpText', style=name, bend=37)]
        yield [create('Café', orientation='vertical', x=123, y=27), *faces, *mixed]
        yield [create('Оа8A'), dict(op='type.edit', runs=[
            dict(start=0, end=2, font='JetBrainsMono-Regular', underline=True),
            dict(start=1, end=3, font='Inter-Regular', fauxItalic=True)])]
        yield [create('BLOOD'), *faces, slant, dict(op='type.edit', text='BLEOOD')]
        yield [create('BLOOD'), *faces, dict(op='type.edit', replace=dict(start=0, end=2, text='é'))]
        yield [create('BLOOD'), *faces, slant, style(font='Inter-Regular', fauxItalic=False)]
        yield [create('AB\nBé', y=83), *faces, under]
        yield [create('Café', box=[20, 30, 213, 90]), *faces, slant]


def fixture(folder, inputs=cases):
    names = []
    reports = []
    for i, (create, *steps) in enumerate(inputs()):
        src = f'source{i}'
        names.append([src, steps])
        run(folder, [create, dict(op='save', path=src+'.psd')])
        out = run(folder, [dict(op='open', path=src+'.psd'), *steps,
                           dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd'),
                           EDIT, dict(op='save', path=f'{i}.edit.png'),
                           dict(op='type.createWorkPath'), dict(op='type.convertToShape'),
                           dict(op='save', path=f'{i}.shape.png'), dict(op='save', path=f'{i}.shape.psd')])
        reports.append(next(v for v in out if 'subpaths' in v))
    (folder/'cases.json').write_text(json.dumps(names))
    (folder/'reports.json').write_text(json.dumps(reports))


def compare(folder):
    reports = json.loads((folder/'reports.json').read_text())
    knots = 0
    exact = 0
    for i, reply in enumerate(reports):
        assert reply == json.loads((folder/f'{i}.reply').read_text()), (i, reply)
        work, shape = paths(folder/f'{i}.shape.psd')
        ref, other = paths(folder/f'{i}.ref.psd')
        assert len(work) == len(shape) == len(ref) == len(other) == reply['subpaths']
        for j, group in enumerate(zip(work, shape, ref, other)):
            a = group[0]
            knots += len(a)
            for b in group[1:]:
                assert a.is_closed() and b.is_closed() and a.operation == b.operation
                assert len(a) == len(b), (i, j, len(a), len(b))
                for k, (u, v) in enumerate(zip(a, b)):
                    assert u.tobytes() == v.tobytes(), (i, j, k, u.anchor, v.anchor)
        run(folder, [dict(op='open', path=f'{i}.type.ref.psd'), EDIT, dict(op='save', path=f'{i}.import.png')])

        with Image.open(folder/f'{i}.png') as live:
            size = live.size

        def img(name):
            p = folder/f'{i}.{name}'
            if name.endswith('rgba'):
                raw = p.read_bytes()
                assert len(raw) == size[0]*size[1]*4
            else:
                with Image.open(p) as image:
                    assert image.size == size
                    raw = image.convert('RGBa').tobytes()
            return Image.frombytes('RGBA', size, raw)

        for left, right in [('png', 'live.rgba'), ('shape.png', 'shape.rgba'), ('edit.png', 'edit.rgba'),
                            ('import.png', 'edit.rgba'), ('edit.png', 'blood.rgba')]:
            peak = max(hi for _, hi in ImageChops.difference(img(left), img(right)).getextrema())
            assert peak <= 1, (i, left, right, peak)
            exact += peak == 0
    print(f'PhotoCraft: {len(reports)} work path/shape pairs, {knots} knots, '
          f'{exact}/{5*len(reports)} exact RGBA comparisons (tolerance 1)')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
