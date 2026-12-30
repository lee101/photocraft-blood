"""Transform Selection: compare full replies and the canvas region via PSD."""
from pathlib import Path
import tempfile
from PIL import Image

from check_fx import oracle
from check_fill import run
import check_lasso
from check_marquee import rect


def transform(**params):
    return dict(op='select.transformSelection', **params)


def cases():
    for start in ([], [rect(50, 56, 146, 97)], [rect(10, 16, 191, 186, ellipse=True)]):
        for method in ('nearest', 'bilinear', 'bicubic'):
            for params in (
                {}, dict(dx=5, dy=-20, stepName='Move Selection'), dict(x=-3.5, y=8.125),
                dict(scaleX=-100), dict(scaleY=-100), dict(scaleX=173, scaleY=121),
                dict(rotate=90), dict(rotate=180), dict(rotate=-18.5),
                dict(skewX=14, skewY=-6), dict(rotate=29, scaleX=125, scaleY=119),
                dict(matrix=[1, 0.2, -0.15, 1, 1.25, -2]),
                dict(quad=[[23, 33], [227, 7], [237, 220], [30, 228]]),
                dict(rect=[0, 0, 256, 256], corners=[[10, 40], [256, 0], [265, 279], [12, 189]]),
                dict(scaleX=42, scaleY=61), dict(scaleX=66, scaleY=150, rotate=9)):
                yield start+[transform(interpolation=method, **params)]
        for ref in ('center', 'topLeft', 'top', 'topRight', 'left', 'right', 'bottomLeft',
                    'bottom', 'bottomRight', [102.25, 128.5]):
            yield start+[transform(rotate=18, reference=ref)]
        for dx, dy in ((130, -83), (1024, -1234), (-123, 45)):
            yield start+[transform(dx=dx, dy=dy), transform(dx=-dx, dy=-dy)]
        for method in ('bicubic', 'bicubicAutomatic', 'bicubicSharper', 'bicubicSmoother'):
            for sx, sy, turn in ((137, 81, 7), (15, 22, 0), (33, 33, 45), (110, 27, 0)):
                yield start+[transform(interpolation=method, scaleX=sx, scaleY=sy, rotate=turn)]
        for q in ([[70, 84], [168, 81], [197, 167], [21, 155]],
                  [[44, 18], [206, 23], [150, 155], [96, 151]],
                  [[120, 120], [158, 116], [171, 155], [86, 162]]):
            yield start+[transform(interpolation='bicubic', quad=q)]
        yield start+[transform(dx=-137, dy=19), transform(rotate=17), transform(dx=137, dy=-19)]


def fixture(folder):
    check_lasso.fixture(folder, cases)
    run(folder, [dict(op='open', path='input.psd'), dict(op='save', path='before.png'),
                 rect(12, 17, 218, 199, ellipse=True, feather=3.25),
                 transform(dx=300, dy=201), transform(dx=-300, dy=-201),
                 transform(rotate=-17, scaleX=74, interpolation='bicubic'),
                 dict(op='save', path='after.png')])
    assert Image.open(folder/'before.png').convert('RGBA').tobytes() == Image.open(folder/'after.png').convert('RGBA').tobytes()


def compare(folder):
    check_lasso.compare(folder, 'Transform Selection')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'modify', 'engine-core')
        compare(folder)
