"""Check Mixer Brush on translucent CMYK stacks, including Sample All Layers."""
from pathlib import Path
import tempfile

from check_fx import oracle
import check_press_layers as press
import check_split


def cases():
    select = dict(op='select.rect', x=7, y=8, width=57, height=32, ellipse=True, antiAlias=True)
    sample = dict(op='paint.mixerLoad', x=15, y=18)
    grid = dict(op='brush.mixer.sample', points=[[24.5, 19.5]], size=15)
    dot = dict(op='paint.mixerBrush', size=13, points=[[26.5, 23.5]], seed=37)
    drag = dict(dot, points=[[16, 14, .4], [23, 36, .87], [59, 13, .55]], hardness=.37)
    for src in ('solo', 'ink00', 'ink01', 'three'):
        for c in (dot, drag):
            for target in (None, dict(color=3), dict(colors=[0, 2])):
                cmd = dict(c, wet=43, mix=65, color='#1488bd', load=23, flow=41)
                if target:
                    cmd['target'] = target
                yield [src], [cmd], 1
                yield [src], [select, cmd], 1
                yield [src], [dict(cmd, sampleAllLayers=True)], 1
            for first in (grid, sample, dict(grid, sampleAllLayers=True)):
                yield [src], [first, c], 1

    for i in range(1, len(press.MODES)):
        for alpha in (0, 1):
            src = [f'ink{i}{alpha}']
            yield src, [dict(drag, sampleAllLayers=True)], 1
            yield src, [dict(grid, sampleAllLayers=True), dot], 1


def fixture(folder):
    press.inputs(folder)
    check_split.fixture(folder, cases)


def compare(folder):
    check_split.compare(folder, cases)
    jobs = list(cases())
    for i in range(len(jobs)):
        ref = press.layers(folder/f'{i}-0.ref.psd')
        for path in (f'{i}-0.psd',f'{i}-0.import.psd',f'{len(jobs)+i}-0.ref.psd'):
            assert press.layers(folder/path) == ref, path


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root, 'split', 'engine-paint')
        compare(root)
