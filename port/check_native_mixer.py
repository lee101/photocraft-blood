"""Mixer Brush: compare native color planes, previews, state and damage both ways."""
from pathlib import Path
import tempfile

import check_cmyk
import check_lab
from check_fx import oracle


def cases():
    select = dict(op='select.rect', x=26, y=28, width=87, height=46, ellipse=True, antiAlias=True)
    clean = dict(op='brush.mixer.clean')
    load = dict(op='brush.mixer.load', color='#c64494')
    sample = dict(op='paint.mixerLoad', x=43, y=36)
    grid = dict(op='brush.mixer.sample', points=[[43.5, 36.5]], size=15)
    dot = dict(op='paint.mixerBrush', points=[[39.5, 33.5]], size=17, seed=37)
    drag = dict(dot, points=[[24, 34, .4], [81, 71, .82], [132, 26, .67]],
                spacing=.24, hardness=.42, flow=38)
    for mode in ('g', 'rgb', 'lab', 'press'):
        targets = [None] if mode == 'g' else [None, dict(color=1), dict(colors=[0, 2])]
        if mode == 'press':
            targets.extend([dict(color=3), dict(colors=[1, 2, 3])])
        for target in targets:
            params = dict(target=target) if target else {}
            for wet, mix in [(0, 0), (5, 83), (43, 65), (95, 100)]:
                for c in (dot, drag):
                    cmd = dict(c, wet=wet, mix=mix, color='#2369c7', **params)
                    yield [mode+'0'], [cmd], 1
                    yield [mode+'2'], [select, cmd], 1
            yield [mode+'1'], [clean, dict(drag, **params)], 1
            yield [mode+'0'], [load, dict(drag, cleanAfterStroke=False, loadAfterStroke=False, **params),
                                dict(dot, mix=32, **params)], 1
            if not target:
                for first in (sample, dict(sample, size=11), grid, dict(grid, sampleAllLayers=True)):
                    yield [mode+'0'], [first, drag, dot], 1
                yield [mode+'2'], [dict(drag, sampleAllLayers=True)], 1
                yield [mode+'0'], [select, dict(drag, brush=dict(pressureSize=True,
                    transfer=dict(enabled=True, mix=dict(control='fade', fadeSteps=17),
                                  wetness=dict(control='penPressure'))))], 1


def fixture(folder):
    check_cmyk.fixture(folder, cases)


def compare(folder):
    check_lab.compare(folder, cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root, 'split', 'engine-paint')
        compare(root)
