"""Vertical Roman rotation, mixed runs, and editable exchange with PhotoCraft."""
from pathlib import Path
import tempfile

from check_fx import oracle
from psd_tools import PSDImage

from check_type_marks import compare as compare_ink, fixture as run_cases, style


def cases():
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', text=text, font=font, size=36, orientation='vertical',
                             x=145, y=24, color=0xff285890), **params)

        turn = style(rotateRoman=True)
        for value in ('A', 'B8O', 'ABC', 'AVTo', 'a e', 'Café', 'Cafe\u0301', 'x\u0301V',
                      'AB\nCD', '12.3!', 'аБ', 'αβπ', 'iWm', 'A©B', 'a±b', 'a—b', 'A…B'):
            yield [create(value), turn]
        for patch in (style(range=[1, 3], rotateRoman=True), style(range=[3, 0], rotateRoman=True),
                      style(range=[2, 4], rotateRoman=True, size=24),
                      dict(op='type.edit', runs=[dict(start=0, end=2, rotateRoman=True)])):
            yield [create('B8OA'), patch]
        for patch in (style(tracking=75), style(fauxItalic=True), style(fauxBold=True),
                      style(underline=True, strikethrough=True), style(baselineShift=6),
                      style(horizontalScale=125, verticalScale=80), style(baseline='superscript'),
                      style(caps='small'), style(kerning='optical'), style(range=[1, 3], color='#cc2266'),
                      style(rotateRoman=False), dict(op='type.edit', text='AVa')):
            yield [create('B8Oa'), turn, patch]
        yield [create('B8O', box=[34, 22, 146, 180]), turn]
        yield [create('B8O', orientation='horizontal', x=20, y=80), turn]
        yield [create('B8O', rotateRoman=True), style(size=40)]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create('B8O'), turn, dict(op='type.warpText', style=name, bend=37)]


def fixture(folder):
    run_cases(folder, cases)


def directions(path):
    layer = PSDImage.open(path)[-1]
    runs = layer.engine_dict['StyleRun']
    values = []
    for n, run in zip(runs['RunLengthArray'], runs['RunArray'], strict=True):
        direction = int(run['StyleSheet']['StyleSheetData']['BaselineDirection'])
        assert direction in (1, 2)
        values.extend([direction] * int(n))
    assert len(values) == len(layer.text.encode('utf-16-be')) // 2 + 1
    return layer.text, values[:-1]


def compare(folder):
    for i, (create, *steps) in enumerate(cases()):
        blood = directions(folder / f'{i}.psd')
        assert blood == directions(folder / f'{i}.type.ref.psd'), i
        if create.get('rotateRoman') or steps == [style(rotateRoman=True)]:
            assert set(blood[1]) == {2}, i
    compare_ink(folder)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
