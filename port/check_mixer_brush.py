"""Compare actual Mixer Brush commands, state transitions, damage and saved layers."""
from pathlib import Path
import tempfile

import check_rgb_fill
from check_fx import oracle
from check_rgb_sampled import bitmap


def cases():
    select = dict(op='select.rect', x=7, y=8, width=57, height=32, ellipse=True, antiAlias=True)
    new = dict(op='layer.new.layer', name='Glaze')
    clean = dict(op='brush.mixer.clean')
    load = dict(op='brush.mixer.load', color='#db4196')
    sample = dict(op='paint.mixerLoad', x=15, y=18)
    dot = dict(op='paint.mixerBrush', size=13, points=[[26.5, 23.5]], seed=37)
    drag = dict(dot, points=[[6, 14, .4], [23, 36, .87], [64, 9, .55]], hardness=.37)
    for src in ('alpha', 'opaque'):
        for wet, mix in [(0, 0), (0, 100), (3, 67), (45, 32), (65, 0), (75, 100), (100, 100)]:
            for c in (dot, drag):
                cmd = dict(c, wet=wet, mix=mix, color='#1488bd', load=23, flow=41)
                yield [src], [cmd], 1
                yield [src], [select, cmd], 1
                yield [src], [new, cmd], 1
                yield [src], [new, dict(cmd, sampleAllLayers=True)], 1
                yield [src], [clean, dict(cmd, color='#000000')], 1
        for use_clean in (False, True):
            for reload in (False, True):
                for first in (clean, load, sample):
                    yield [src], [first, dict(drag, cleanAfterStroke=use_clean, loadAfterStroke=reload),
                                  dict(dot, size=18, wet=60, mix=51)], 1
        for brush in [
            dict(pressureSize=True), dict(roundness=.38, angle=-38), dict(flow=.45, opacity=.27),
            dict(mixer=dict(wet=.13, mix=.74, flow=.32)),
            dict(transfer=dict(enabled=True, wetness=dict(control='penPressure', jitter=.15),
                               mix=dict(control='fade', fadeSteps=14), flow=dict(jitter=.21))),
            dict(scattering=dict(enabled=True, count=2, scatter=dict(jitter=.36))),
            dict(texture=dict(enabled=True, eachTip=True, depth=.5)),
        ]:
            yield [src], [dict(drag, brush=brush, color='#225588')], 1
        for n in [1, 5, 100]:
            yield [src], [dict(dot, size=6, spacing=.87, smoothing=False, wet=0, load=n,
                               points=[[x, 25] for x in (6, 70)*10])], 1
        yield [src], [dict(dot, mixerState=dict(reservoir=[.3,.6,.5,1], amount=.36, pickup=[.1,.2,.3,1]))], 1
        yield [src], [dict(op='brush.mixer.autoClean'), dict(op='brush.mixer.autoLoad', on=False),
                      dict(op='brush.mixer.sampleAllLayers'), load, drag, dot], 1
        for size in (1, 'point', 3, 5, 11, 31, 51, 101):
            yield [src], [dict(sample, size=size, x=2.5), drag], 1
        for brush in ({}, dict(roundness=.55, angle=24, flipX=True)):
            pick = dict(op='brush.mixer.sample', points=[[20.5,23.5]], size=19, brush=brush)
            for wet in (0, 32, 100):
                yield [src], [pick, dict(drag, wet=wet, brush=brush), dot], 1
            yield [src], [new, pick, dot], 1
            yield [src], [new, dict(pick, sampleAllLayers=True), drag], 1
        for brush in (dict(tip=bitmap(9, 11, False, True)), dict(wetEdges=True),
                      dict(noise=True), dict(aliased=True), dict(roundness=.2, angle=80),
                      dict(dualBrush=dict(enabled=True, size=11)),
                      dict(transfer=dict(enabled=True, wetness=dict(control='rotation')))):
            for c in (dot, drag, dict(drag, smoothing=False)):
                yield [src], [dict(c, brush=brush, color='#638deb')], 1
        for wet in (0, 6, 100):
            yield [src], [dict(dot, size=12, wet=wet, points=[[-7.5, 9], [63, 22], [23, 48], [21, 14]])], 1
            yield [src], [dict(dot, size=12, wet=wet, points=[[7,8,1,0,0,0,0],[7,8,1,0,0,0,350]],
                               brush=dict(buildUp=True))], 1
        for size in (1, 2, 3, 6, 18, 42):
            yield [src], [dict(dot, size=size, points=[[26.1, 23.3]], flow=0, wet=0, load=0)], 1
            yield [src], [dict(drag, size=size, spacing=.43, color=[.78, .24, .17, .58])], 1
        axis = dict(control='rotation', minimum=.1, jitter=.18)
        transfer = dict(enabled=True, mix=axis, wetness=axis)
        for present in (False, True):
            points = [dict(x=15, y=12, rotation=0, rotationPresent=present),
                      dict(x=48, y=32, rotation=212, rotationPresent=present)]
            yield [src], [dict(dot, points=points, brush=dict(transfer=transfer))], 1
        flat = dict(op='edit.fill', color='#3b22ac', opacity=37)
        yield [src], [new, flat, dict(drag, sampleAllLayers=True, wet=53, mix=72)], 1
        yield [src], [new, flat, dict(sample, sampleAllLayers=True), drag], 1


def fixture(folder):
    check_rgb_fill.fixture(folder, cases)


def compare(folder):
    check_rgb_fill.compare(folder, cases, implicit_opaque=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        fixture(root)
        oracle(root, 'split', 'engine-paint')
        compare(root)
