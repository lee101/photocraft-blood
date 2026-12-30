"""Translate editable type through Canvas Size, PSD exchange and outline edits."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage
from PIL import Image

from check_fx import oracle
from check_layer_warp import run
from check_type_marks import compare, fixture as prepare, style


def cases():
    anchors = 'topLeft top topRight left center right bottomLeft bottom bottomRight'.split()
    create = dict(op='type.create', text='Café', font='Inter-Regular', size=42,
                  x=37.25, y=143.5, color=0xff285890)
    for source in ([create], [dict(create, box=[20, 30, 213, 90])],
                   [dict(create, orientation='vertical', x=123, y=27)],
                   [create, style(range=[1, 3], font='JetBrainsMono-Regular', underline=True)],
                   [create, dict(op='type.warpText', style='arc', bend=37)]):
        for anchor in anchors:
            for w, h in ((291, 279), (185, 167)):
                yield [*source, dict(op='image.canvasSize', width=w, height=h, anchor=anchor)]


def fixture(folder):
    prepare(folder, cases)


def verify(folder):
    for i, steps in enumerate(cases()):
        a = PSDImage.open(folder/f'{i}.psd')
        b = PSDImage.open(folder/f'{i}.type.ref.psd')
        assert a.size == b.size == (steps[-1]['width'], steps[-1]['height'])
        assert a[-1].kind == b[-1].kind == 'type'
        assert a[-1].transform == b[-1].transform, (i, a[-1].transform, b[-1].transform)
        run(folder, [dict(op='open', path=f'{i}.psd'),
                     dict(op='save', path='exchange.tif', tiff_layers=True, tiff_zip=True),
                     dict(op='open', path='exchange.tif'),
                     dict(op='image.canvasSize', width=256, height=256, anchor=steps[-1]['anchor']),
                     dict(op='save', path='restored.png')])
        run(folder, [dict(op='open', path=f'source{i}.psd'), *steps[1:-1],
                     dict(op='save', path='original.png')])
        with Image.open(folder/'restored.png') as actual, Image.open(folder/'original.png') as expected:
            assert actual.size == expected.size
            assert actual.convert('RGBA').tobytes() == expected.convert('RGBA').tobytes(), i
    compare(folder)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder, 'type_marks', 'engine-core')
        verify(folder)
