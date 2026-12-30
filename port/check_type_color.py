"""Compare per-character color passes, PSD exchange and conversion with PhotoCraft."""
from pathlib import Path
import tempfile

from check_fx import oracle
from check_type_marks import compare, fixture as run_cases, style


def cases():
    red = style(range=[1, 3], color='#dc3814')
    green = style(range=[4, 2], color='31bc6f')
    glass = style(range=[1, 4], color='#f4772980')
    blue = style(range=[0, 2], color=[0, 0.5, 1, 1])
    deco = style(underline=True, strikethrough=True)
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', font=font, text=text, size=44,
                             x=26, y=122, color=0xff285890), **params)
        yield [create('Café'), red]
        yield [create('BLOOD'), red, green, blue]
        yield [create('BLOOD'), glass, deco]
        yield [create('BLOOD'), red, style(range=[1, 2], color='#285890')]
        yield [create('ABCD'), style(range=[1, 2], color='#11223300')]
        yield [create('BéОD'), red, green, style(range=[2, 3], font='Inter-SemiBold', size=60)]
        yield [create('gypA', orientation='vertical', y=24, x=120), blue, glass, deco]
        yield [create('Café'), red, dict(op='type.edit', text='Cafgé')]
        yield [create('B8O'), red, dict(op='type.edit', replace=dict(start=1, end=2, text='éé'))]
        yield [create('gyp'), glass, dict(op='type.edit', runs=[
            dict(start=0, end=1, color='#f17240', size=60),
            dict(start=2, end=3, color=[0, 1, 0, 0.6], underline=True)])]
        yield [create('AB\nCD', y=82), blue, red, green, deco]
        yield [create('Café', box=[20, 30, 218, 85]), glass, red]
        yield [create('B B'), style(range=[1, 2], color='#e0ac22', underline=True)]
        yield [create('BLOOD'), red, style(color='#303030')]
        for aa in ('none', 'smooth', 'sharp', 'strong'):
            yield [create('OOOO', antialias=aa, tracking=-310, size=65), glass,
                   style(range=[2, 3], color='#285890')]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create('B8O'), red, green, dict(op='type.warpText', style=name, bend=37)]


def fixture(folder):
    run_cases(folder, cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
