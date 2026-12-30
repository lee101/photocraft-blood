"""Marquee masks and command results against pinned PhotoCraft."""
from pathlib import Path
import tempfile

from check_fx import oracle
import check_lasso


def rect(x, y, w, h, **params):
    return dict(op='select.rect', x=x, y=y, width=w, height=h, **params)


def cases():
    # A final isolated pixel lets PSD transport a result even after deselection.
    marker = rect(255, 255, 1, 1, mode='add')
    for w in range(1, 8):
        for h in range(1, 8):
            for aa in (False, True):
                yield [rect(17, 29, w, h, ellipse=True, antiAlias=aa), marker]
    for box in [(-2, 20, 3, 3), (254, 253, 4, 4), (-90, -12, 177, 138),
                (30, 74, 114, 103), (128, 142, 211, 73), (36, 43, 3, 187),
                (13, 162, 231, 2), (7, 11, 224, 233)]:
        for ellipse, aa in ((False, False), (True, False), (True, True)):
            for mode in ('replace', 'add', 'subtract', 'intersect'):
                for feather in (0, 3.25):
                    yield [rect(*box, ellipse=ellipse, antiAlias=aa, mode=mode, feather=feather), marker]
    for feather in (-1, 0.05, 0.2, 0.5, 1, 4.1, 10, 32, 100, 1001):
        for ellipse in (True, False):
            yield [rect(12, 7, 209, 235, ellipse=ellipse, feather=feather), marker]
    for line, box in [('row', (0, 78, 256, 1)), ('column', (71, 0, 1, 256))]:
        for mode in ('replace', 'add', 'subtract', 'intersect'):
            yield [rect(*box, line=line, mode=mode), marker]
        yield [rect(*box, line=line), rect(*box, line=line, mode='subtract'), marker]
    for box in [(6, 8, 0, 15), (10, 9, -1, 12), (400, 420, 5, 5)]:
        for ellipse in (True, False):
            yield [rect(*box, ellipse=ellipse), marker]
    yield [dict(op='select.all'), rect(21, 39, 210, 119, ellipse=True, mode='subtract')]
    yield [dict(op='select.inverse')]
    yield [dict(op='select.all'), dict(op='select.inverse'), marker]
    yield [dict(op='select.deselect'), rect(14, 15, 49, 50, ellipse=True, mode='intersect'), marker]
    yield [rect(50, 60, 16, 13, ellipse=True), rect(50, 60, 16, 13, ellipse=True, mode='subtract')]
    yield [rect(50, 60, 16, 13, ellipse=True), rect(50, 60, 16, 13, ellipse=True, mode='subtract', feather=0.05), marker]


def fixture(folder):
    check_lasso.fixture(folder, cases)


def compare(folder):
    check_lasso.compare(folder, 'Marquee')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'modify', 'engine-core')
        compare(folder)
