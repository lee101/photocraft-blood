"""Compare faux bold ink with PhotoCraft, including its regular-weight vector conversion."""
from pathlib import Path
import tempfile

from check_fx import oracle
from check_type_marks import compare, fixture as run_cases, style


def cases():
    bold = style(fauxBold=True)
    span = style(range=[1, 3], fauxBold=True)
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', font=font, text=text, size=48,
                             x=24, y=132, color=0xff285890), **params)
        for size in (10, 18, 24, 33, 54, 83):
            yield [create('A8O', size=size), bold]
        yield [create('Café', fauxBold=True)]
        yield [create('AVAR'), span]
        yield [create('H2O'), span, style(range=[1, 2], baseline='subscript')]
        yield [create('X2'), bold, style(range=[1, 2], baseline='superscript')]
        yield [create('BCDE'), bold, style(range=[1, 3], fauxBold=False)]
        yield [create('gÅÉ'), bold, style(fauxItalic=True)]
        yield [create('B8O'), bold, style(horizontalScale=130, verticalScale=75)]
        yield [create('HÖW'), span, style(underline=True, strikethrough=True)]
        yield [create('Café'), span, style(range=[0, 2], color='#e04931aa')]
        yield [create('ЖЯб'), bold]
        yield [create('IO8', orientation='vertical', x=120, y=25), span]
        yield [create('AB\nCD', box=[30, 40, 190, 160]), span]
        yield [create('ABC'), span, dict(op='type.edit', replace=dict(start=2, end=2, text='é'))]
        yield [create('ABCD'), dict(op='type.edit', runs=[
            dict(start=0, end=2, fauxBold=True, fauxItalic=True),
            dict(start=1, end=3, fauxBold=False)])]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create('B8O'), span, dict(op='type.warpText', style=name, bend=37)]


def fixture(folder):
    run_cases(folder, cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
