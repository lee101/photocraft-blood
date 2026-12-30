"""Differential mixed sizes, tracking, leading, layout and PSD interchange."""
from pathlib import Path
import tempfile

from check_fx import oracle
from check_type_marks import compare, fixture as run_cases, style


def cases():
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', font=font, text=text, size=42,
                             x=24, y=120, color=0xff285890), **params)
        small = style(range=[1, 3], size=23)
        big = style(range=[4, 2], size=56)
        space = style(range=[1, 4], tracking=125)
        deco = style(underline=True, strikethrough=True)
        yield [create('Café'), small]
        yield [create('Café'), big, small, deco]
        yield [create('ABОé'), small, big, space]
        yield [create('AVAR'), space]
        yield [create('BLOOD'), style(range=[0, 2], tracking=-55), small]
        yield [create('gyp'), small, style(range=[0, 1], size=57.5), deco]
        yield [create('BLOOD'), small, big, style(range=[0, 2], font='JetBrainsMono-Regular')]
        yield [create('Café'), big, dict(op='type.edit', text='Cafgée')]
        yield [create('ABCD'), small, dict(op='type.edit', replace=dict(start=2, end=4, text='é'))]
        yield [create('B8O'), dict(op='type.edit', runs=[
            dict(start=1, end=3, size=36, tracking=70),
            dict(start=0, end=2, size=52, fauxItalic=True)])]
        yield [create('BLOOD'), small, style(tracking=50), style(range=[1, 4], trackingBy=-20)]
        yield [create('Café', box=[20, 30, 218, 96]), small, big, deco]
        yield [create('AB\ncd', y=80), small, big, style(range=[3, 5], leading=70)]
        yield [create('AB\ncd', y=80), small, style(range=[3, 5], leadingBy=12), deco]
        yield [create('AB\ncd', y=80), big, style(leading=80), style(range=[3, 5], leadingBy=-10)]
        yield [create('Café', orientation='vertical', x=123, y=25), small, big]
        yield [create('Café', orientation='vertical', x=123, y=25), small, space, deco]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create('B8O'), small, big, dict(op='type.warpText', style=name, bend=37)]
        yield [create('AB\ncd', y=80), style(leading='auto'), style(range=[3, 4], size=52)]
        yield [create('AB\ncd', y=80), style(leading='auto'), style(range=[3, 5], leadingBy=8)]
        yield [create('AB\ncd', y=80), dict(op='type.edit', runs=[
            dict(start=3, end=5, leading='auto', size=36, tracking=80)])]


def fixture(folder):
    run_cases(folder, cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
