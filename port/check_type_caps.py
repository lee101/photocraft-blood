"""Compare editable case styling, expanded glyphs and shape conversion with PhotoCraft."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage

from check_fx import oracle
from check_type_marks import compare as compare_ink, fixture as run_cases, style


def cases():
    upper = style(caps='all')
    small = style(caps='small')
    deco = style(underline=True, strikethrough=True)
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(text, **params):
            return dict(dict(op='type.create', font=font, text=text, size=42,
                             x=20, y=120, color=0xff285890), **params)
        for caps in (upper, small):
            for text in ('Café', 'abc', 'To Wa', 'Привет', 'Aßa', 'ﬃO', 'ÉvA', 'Av\nTo'):
                yield [create(text), caps]
            yield [create('aBcD'), caps, deco]
            yield [create('aBcD'), caps, style(horizontalScale=130, verticalScale=85)]
            yield [create('oVa'), caps, style(kerning='optical')]
            yield [create('AvWa'), caps, style(tracking=80, fauxItalic=True, fauxBold=True)]
            yield [create('aBc', orientation='vertical', x=120, y=25), caps]
            yield [create('abc', box=[15, 35, 208, 99]), caps]
            yield [create('Aßé'), caps, style(range=[1, 2], color='#991133')]
            yield [create('aBc'), caps, style(range=[1, 3], baseline='superscript')]
            yield [create('aBc'), caps, style(caps='normal')]
        yield [create('Café'), style(range=[3, 1], caps='allCaps')]
        yield [create('Café'), style(range=[0, 3], caps='smallCaps')]
        yield [create('aBcD'), dict(op='type.edit', runs=[
            dict(start=0, end=3, caps='all'), dict(start=1, end=4, caps='small')])]
        yield [create('aßB'), small, dict(op='type.edit', replace=dict(start=2, end=2, text='é'))]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create('aBc'), small, dict(op='type.warpText', style=name, bend=37)]
        yield [create('abc'), small, dict(op='type.warpText', style='arc', bend=-50)]
        yield [create('abc'), small, style(leading='auto'), deco]
        yield [create('Abßc'), small, style(fauxBold=True), deco]
        yield [create('aß\ncD'), small, deco]
        yield [create('aßc'), small, style(kerning='optical')]
        yield [create('Straße'), upper, dict(op='type.edit', replace=dict(start=4, end=5, text='s'))]
        yield [create('ABC'), small, dict(op='type.edit', text='abc')]
        yield [create('éoa'), small, style(range=[0, 2], font='Inter-SemiBold')]
        yield [create('αβΩ'), small]
        yield [create('aßc'), small, style(caps='normal')]


def fixture(folder):
    run_cases(folder, cases)


def case_runs(path, source):
    layer = PSDImage.open(path)[-1]
    assert layer.text.replace('\r', '\n') == source, path
    runs = layer.engine_dict['StyleRun']
    modes = []
    for run, length in zip(runs['RunArray'], runs['RunLengthArray'], strict=True):
        modes.extend([int(run['StyleSheet']['StyleSheetData'].get('FontCaps', 0))] * int(length))
    assert len(modes) == len(source.encode('utf-16-be')) // 2 + 1, path
    return modes


def compare(folder):
    for i, (create, *steps) in enumerate(cases()):
        source = create['text']
        for step in steps:
            source = step.get('text', source)
            if 'replace' in step:
                sub = step['replace']
                source = source[:sub['start']] + sub['text'] + source[sub['end']:]
        actual = case_runs(folder / f'{i}.psd', source)
        assert actual == case_runs(folder / f'{i}.type.ref.psd', source), i
    compare_ink(folder)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
