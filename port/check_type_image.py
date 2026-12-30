"""Compare editable Image Size transforms, renders and paths against PhotoCraft."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage
from check_fx import oracle
from check_type_marks import compare, fixture as prepare, style


def cases():
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        create = dict(op='type.create', text='Café', font=font, size=42,
                      x=37.25, y=143.5, color=0xff285890)
        for source in ([create], [dict(create, text='AB\nBé', box=[20, 30, 213, 160])],
                       [dict(create, orientation='vertical', x=123, y=27)],
                       [create, style(range=[1, 3], font='JetBrainsMono-Regular', underline=True)],
                       [create, dict(op='type.warpText', style='arc', bend=37)],
                       [create, style(fauxItalic=True, strikethrough=True)],
                       [dict(create, text='AVAR', italic=True)]):
            for w, h in ((384, 384), (128, 128), (291, 179), (185, 367)):
                yield [*source, dict(op='image.imageSize', width=w, height=h)]
            yield [*source, dict(op='image.imageSize', width=320, height=180),
                   dict(op='image.imageSize', width=195, height=260)]
            yield [*source, dict(op='image.imageSize', resolution=144)]
            yield [*source, dict(op='image.imageSize', resolution=108, keepPrintSize=True)]
            yield [*source, dict(op='image.imageSize', resolution=96, width=197, height=311)]
            yield [*source, dict(op='image.imageSize', width=219, height=289),
                   dict(op='type.edit', text='CaBé')]
            yield [*source, dict(op='image.imageSize', resolution=144),
                   dict(op='type.edit', size=31, leading=40)]
            yield [*source, dict(op='image.imageSize', resolution=144),
                   style(size=31, leading=40)]
            yield [*source, dict(op='image.imageSize', resolution=144),
                   dict(op='type.edit', runs=[dict(start=0, end=2, size=30, leading=38, baselineShift=3)])]


def fixture(folder):
    prepare(folder, cases)


def verify(folder):
    def metrics(layer):
        return [(float(s['FontSize']), float(s['Leading']))
                for run in layer.engine_dict['StyleRun']['RunArray']
                for s in [run['StyleSheet']['StyleSheetData']]]

    for i, steps in enumerate(cases()):
        a = PSDImage.open(folder/f'{i}.psd')
        b = PSDImage.open(folder/f'{i}.type.ref.psd')
        assert a.size == b.size
        assert a[-1].kind == b[-1].kind == 'type'
        assert a[-1].transform == b[-1].transform, (i, a[-1].transform, b[-1].transform)
        assert metrics(a[-1]) == metrics(b[-1]), (i, metrics(a[-1]), metrics(b[-1]))
    compare(folder)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        verify(folder)
