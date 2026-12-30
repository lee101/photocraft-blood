"""Compare combined letters with the pinned engine, including fresh text edits."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage

from check_fx import oracle
from check_type_marks import compare as compare_ink, fixture as run_cases, style


def cases():
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def create(**params):
            return dict(dict(op='type.create', text='A', font=font, size=42,
                             x=22, y=120, color=0xff285890), **params)

        def text(value):
            return dict(op='type.edit', text=value)

        for value in ('Cafe\u0301', 'a\u030a', 'A\u0308', 'n\u0303', 'e\u0301V',
                      'A\u030a\u0301', 'и\u0306', 'α\u0301', 'u\u0308', 'a\u0301b',
                      'a\u0301', 'ö', 'a\u0301\no\u0308', 'a\u0302\u0301', 'c\u0327',
                      'x\u0301', 'a\u0301V', 'q\u0308', 'o\u0308o\u0308', 'VäT',
                      'a\u0308\u0301', 'o\u0301\u0308', 'a\u030a\u0301'):
            yield [create(), text(value)]
        for s in (style(caps='all'), style(caps='small'), style(kerning='optical'),
                  style(underline=True, strikethrough=True), style(horizontalScale=135),
                  style(fauxItalic=True, fauxBold=True), style(tracking=75),
                  style(range=[1, 3], color='#bb3355')):
            yield [create(), text('Ve\u0301b'), s]
        yield [create(), text('Ve\u0301b'), dict(op='type.edit', replace=dict(start=2, end=3, text=''))]
        yield [create(), text('Ve\u0301b'), dict(op='type.edit', replace=dict(start=3, end=3, text='Z'))]
        yield [create(orientation='vertical', x=132, y=28), text('Ve\u0301b')]
        yield [create(box=[18, 28, 206, 120]), text('Cafe\u0301')]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [create(), text('a\u0308Ve\u0301'), dict(op='type.warpText', style=name, bend=37)]
        for value in ('x\u0301\u0308', 'q\u0308\u0301', 'j\u0301', 'i\u030b', 'B\u0301',
                      'B\u0301a', 'x\u0301V', 'x\u0301a', 'A\u030a\u0301V', 'Cafe\u0301!'):
            yield [create(), text(value)]
        for s in (style(fauxBold=True), style(underline=True), style(tracking=40),
                  style(horizontalScale=130), style(verticalScale=70), style(fauxItalic=True)):
            yield [create(), text('Bx\u0301V'), s]


def fixture(folder):
    run_cases(folder, cases)


def compare(folder):
    for i, (_, edit, *steps) in enumerate(cases()):
        original = edit['text']
        for step in steps:
            if 'replace' in step:
                sub = step['replace']
                original = original[:sub['start']] + sub['text'] + original[sub['end']:]
        for suffix in ('.psd', '.type.ref.psd'):
            layer = PSDImage.open(folder / f'{i}{suffix}')[-1]
            assert layer.text.replace('\r', '\n') == original, (i, suffix)
    compare_ink(folder)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        compare(folder)
