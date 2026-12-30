"""Compare Type Mask bounds and GRAY8 coverage with PhotoCraft's engine-vector."""
import json
from pathlib import Path
import tempfile

from psd_tools import PSDImage

from check_fx import oracle
from check_layer_warp import run
from check_marquee import rect


def cases():
    for font in ('Inter-Regular', 'Inter-SemiBold', 'JetBrainsMono-Regular'):
        def mask(text='B8O', **kw):
            return dict(dict(op='type.createSelection', text=text, font=font,
                             size=42, x=36, y=130), **kw)

        for aa in ('none', 'smooth', 'sharp', 'strong', 'crisp'):
            for value in ('A', 'Café', 'Ve\u0301', 'gyp', 'АБ'):
                yield [mask(value, antialias=aa)]
        for props in (dict(box=[10, 24, 200, 120]), dict(orientation='vertical', y=20),
                      dict(orientation='vertical', rotateRoman=True, y=20),
                      dict(color='#ff446600'), dict(color='#22667744'), dict(tracking=60),
                      dict(horizontalScale=125, verticalScale=80), dict(underline=True),
                      dict(strikethrough=True), dict(fauxItalic=True), dict(fauxBold=True),
                      dict(x=-15, y=17), dict(x=215, y=270)):
            yield [mask(**props)]
        for op in ('add', 'subtract', 'intersect', 'replace', 'new'):
            yield [mask(), mask('O8', x=48, operation=op)]
            yield [mask(x=-48), mask('O8', x=-33, operation=op),
                   dict(op='select.transformSelection', dx=100)]
        yield [mask(x=-300), dict(op='select.transformSelection', dx=350)]
        for remove in (True, False):
            yield [mask(op='type.create', color='#77889900'),
                   dict(op='type.createSelection', layer='B8O', removeLayer=remove, antialias='sharp')]
        for name in ('arc arcLower arcUpper arch bulge shellLower shellUpper '
                     'flag wave fish rise fisheye inflate squeeze twist').split():
            yield [mask(op='type.create'), dict(op='type.warpText', style=name, bend=37),
                   dict(op='type.createSelection', layer='B8O', removeLayer=True)]
        yield [mask(op='type.create'), dict(op='type.edit', runs=[
            dict(start=0, end=2, color='#1abe2200', underline=True),
            dict(start=1, end=3, baselineShift=5, fauxItalic=True)]),
               dict(op='type.createSelection', layer='B8O', removeLayer=False)]
        yield [mask(orientation='vertical', y=231),
               dict(op='select.transformSelection', dy=-160)]
    yield [dict(op='type.createSelection', text='Ab', x=10, y=90)]
    for op in ('new', 'add', 'subtract', 'intersect'):
        for seed in ([], [rect(10, 45, 65, 72)]):
            yield seed + [mask('  ', operation=op)]
        yield [rect(12, 57, 74, 75, ellipse=True), mask(operation=op)]


def fixture(folder):
    tests = list(cases())
    (folder/'cases.json').write_text(json.dumps(tests))
    for i, steps in enumerate(tests):
        save = [dict(op='add_layer', name='mask'), dict(op='layer.layerMask.revealSelection'),
                dict(op='save', path=f'{i}.psd')]
        # A corner marker lets the PSD layer mask transport an empty selection.
        marker = [rect(255, 255, 1, 1, mode='add')] if steps[-1].get('text') == '  ' else []
        result = run(folder, steps + marker + save)
        replies = [v for v in result if 'selected' in v and 'bounds' in v and 'changed' not in v]
        (folder/f'{i}.json').write_text(json.dumps(replies))


def compare(folder):
    exact = 0
    for i, steps in enumerate(cases()):
        got = json.loads((folder/f'{i}.json').read_text())
        ref = json.loads((folder/f'{i}.reply').read_text())
        assert got == ref, (i, got, ref)
        expected = (folder/f'{i}.gray').read_bytes()
        doc = PSDImage.open(folder/f'{i}.psd')
        assert len(doc) == 2 + int(any(c.get('removeLayer') is False for c in steps))
        pixels = doc[-1].mask.topil().tobytes()
        if steps[-1].get('text') == '  ':
            assert pixels[-1] == 255 and expected[-1] == 0
            pixels = pixels[:-1] + b'\x00'
        assert len(pixels) == len(expected) == 65536
        assert pixels == expected, (i, sum(a != b for a, b in zip(pixels, expected)))
        exact += 1
    print(f'PhotoCraft: {i+1} Type Mask workflows, exact replies, {exact} byte-exact masks')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_mask', 'engine-vector')
        compare(folder)
