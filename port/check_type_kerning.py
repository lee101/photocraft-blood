"""Compare metrics, optical, manual and caret pair kerning against pinned PhotoCraft."""
from pathlib import Path
import tempfile

from check_fx import oracle
from check_type_marks import compare, fixture as run_cases, style


def cases():
    optical = style(kerning='optical')
    manual = style(kerning=-80)
    span = style(range=[1, 3], kerning=125)
    pair = dict(op='type.edit', kernPair=dict(at=1, by=-20))
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', font=font, text=text, size=48,
                             x=18, y=130, color=0xff285890), **params)
        yield [create('AVATAR'), style(kerning='off')]
        yield [create('AVATAR'), manual]
        yield [create('AVATAR'), span]
        yield [create('AVATAR'), style(range=[1, 4], kerning='off')]
        yield [create('AVATAR'), pair]
        yield [create('AVATAR'), pair, pair]
        yield [create('AVATAR'), manual, style(kerning='metrics')]
        yield [create('ÅVo'), manual, style(horizontalScale=135)]
        yield [create('HiO', orientation='vertical', x=120, y=30), manual]
        yield [create('H2O'), span, style(range=[1, 2], baseline='subscript')]
        yield [create('Café'), manual, style(underline=True, strikethrough=True)]
        yield [create('ABC'), span, dict(op='type.edit', replace=dict(start=2, end=2, text='é'))]
        yield [create('AVATAR'), dict(op='type.edit', runs=[
            dict(start=0, end=2, kerning=-92), dict(start=1, end=4, kerning=72)])]
        for text in ('AVATAR', 'oo', 'To Wa', 'ЖЯб', 'Café', 'B8O', 'Ty.', 'AV\nVA'):
            yield [create(text), optical]
        for size in (10, 24, 96):
            yield [create('AV', size=size), optical]
        yield [create('VAWA'), style(range=[1, 3], kerning='optical')]
        yield [create('VAWA'), optical, pair]
        yield [create('VOA'), optical, style(horizontalScale=130, verticalScale=70)]
        yield [create('AVO'), optical, style(fauxBold=True, underline=True)]
        yield [create('AVO', orientation='vertical', x=120, y=30), optical]
        yield [create('AVO', box=[20, 38, 214, 135]), optical, pair]
        yield [create('AVO'), optical, style(range=[0, 2], horizontalScale=150), pair]
        yield [create('AVO'), optical, style(range=[0, 2], color='#a84822')]
        yield [create('AVO'), manual, style(kerning='optical'), style(range=[1, 3], kerning='off')]
        yield [create('AVO'), optical, style(range=[0, 2], kerning=60)]
        yield [create('AVO'), optical, style(range=[1, 3], font='Inter-SemiBold')]
        yield [create('AVO'), optical, style(range=[1, 3], baseline='subscript')]
        yield [create('AVO'), optical, style(range=[1, 3], tracking=25)]
        yield [create('AVO'), optical, dict(op='type.edit', kerning=-55, range=[0, 2],
                                          replace=dict(start=1, end=1, text='B'))]
        yield [create('AVO'), manual, style(underline=True, horizontalScale=130)]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create('AVO'), optical, dict(op='type.warpText', style=name, bend=37)]


def fixture(folder):
    run_cases(folder, cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
