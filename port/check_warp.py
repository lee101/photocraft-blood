"""Warped selection replies and PSD mask bytes against pinned PhotoCraft."""
from pathlib import Path
import tempfile

from check_fx import oracle
import check_lasso
from check_transform_selection import transform, rect


def cases():
    presets = ('arc arcLower arcUpper arch bulge shellLower shellUpper flag wave '
               'fish rise fisheye inflate squeeze twist').split()
    box = [50, 56, 196, 153]
    for style in presets:
        for method in ('nearest', 'bilinear', 'bicubic'):
            yield [transform(style=style, interpolation=method)]
            yield [rect(50, 56, 146, 97, ellipse=True),
                   transform(style=style, bend=-62, vertical=True, hDistort=12,
                             vDistort=-7, interpolation=method)]
    for us in ([0, 1], [0, 0.4, 1]):
        xs = [a+(b-a)*i/3 for a, b in zip(us, us[1:]) for i in range(3)]+[1]
        pts = [[50+x*146, 56+y*97/3] for y in range(4) for x in xs]
        pts[len(xs)+1] = [217, 162]
        pts[-2] = [38, 81]
        mesh = dict(us=us, vs=[0, 1], points=pts)
        for method in ('nearest', 'bilinear', 'bicubic'):
            yield [rect(50, 56, 146, 97, ellipse=True), transform(mesh=mesh, interpolation=method)]
            yield [transform(warp=dict(style='custom', bounds=box, mesh=mesh), interpolation=method)]
    for method in ('nearest', 'bilinear', 'bicubic'):
        for wrap in (0, .512, 1):
            yield [transform(style='cylinder', values=[45, 193, 204, 40, -.2, .3, wrap],
                             interpolation=method)]
        for style in ('arc', 'twist', 'fish', 'inflate', 'wave'):
            yield [rect(60, 50, 137, 102), transform(style=style, bend=96,
                   rect=[45.6, 34.2, 195.8, 160.07], interpolation=method)]
        yield [transform(mesh=dict(us=[0, 1], vs=[0, 1],
                         points=[[80+x*3, 86+y*2] for y in range(4) for x in range(4)]),
                         interpolation=method)]
    yield [transform(grid=[2, 3])]
    yield [transform(style='arc', bend=0)]
    yield [transform(warp=dict(style='wave', bend=27, bounds=box))]
    yield [transform(dx=-120), transform(style='flag'), transform(dx=120)]


def fixture(folder):
    check_lasso.fixture(folder, cases)


def compare(folder):
    check_lasso.compare(folder, 'Warp')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'modify', 'engine-core')
        compare(folder)
