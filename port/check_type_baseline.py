"""Check script lettering, baseline shifts and glyph scaling against PhotoCraft."""
from pathlib import Path
import tempfile

from check_fx import oracle
from check_type_marks import compare, fixture as run_cases, style


def cases():
    up = style(range=[1, 2], baseline='superscript')
    down = style(range=[2, 1], baseline='subscript')
    rise = style(range=[1, 3], baselineShift=9.5)
    scale = style(range=[1, 3], horizontalScale=135, verticalScale=80)
    deco = style(underline=True, strikethrough=True)
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', font=font, text=text, size=48,
                             x=28, y=130, color=0xff285890), **params)
        yield [create('X2'), up]
        yield [create('H2O'), down]
        yield [create('BLOOD'), rise, style(range=[2, 4], baselineShiftBy=-6)]
        yield [create('Café'), up, rise, deco]
        yield [create('B8O'), down, style(range=[0, 2], fauxItalic=True), deco]
        yield [create('B8O'), scale]
        yield [create('Café'), scale, deco]
        yield [create('AVAR'), scale, rise]
        yield [create('X2'), up, style(range=[1, 2], baseline='normal')]
        yield [create('ABCD'), down, dict(op='type.edit', replace=dict(start=2, end=2, text='é'))]
        yield [create('H2O2'), dict(op='type.edit', runs=[
            dict(start=1, end=2, baseline='subscript', baselineShift=-2, color='#e35929'),
            dict(start=3, end=4, baseline='subscript', horizontalScale=120, verticalScale=150)])]
        yield [create('X2\nH2O', y=75), up, style(range=[4, 5], baseline='subscript')]
        yield [create('H2O', box=[20, 30, 211, 82]), down, rise]
        yield [create('B8O', orientation='vertical', x=120, y=25), up, rise, deco]
        yield [create('B8O', orientation='vertical', x=120, y=25), scale, down]
        yield [create('B8O'), style(verticalScale=150), style(verticalScale=0)]
        yield [create('B8O'), style(horizontalScale=70, verticalScale=125, fauxItalic=True)]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create('B8O'), up, rise, scale, dict(op='type.warpText', style=name, bend=37)]


def fixture(folder):
    run_cases(folder, cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
