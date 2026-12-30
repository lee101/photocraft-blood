"""Magic Wand RGB8, compared byte-for-byte with pinned engine-core."""
import json
from pathlib import Path
import tempfile

from check_fill import run
from check_fx import oracle
from check_match import color_layers, compare as compare_masks
from check_trace import box, soft


def wand(x, y, **options):
    return dict(op='select.magicWand', x=x, y=y, **options)


def cases(seed):
    for contiguous in (True, False):
        for all_layers in (True, False):
            args = dict(contiguous=contiguous, sampleAllLayers=all_layers)
            if seed == 0:
                for x, y in [(0, 0), (15.95, 4.5), (73, 7), (86, 12), (110, 5), (176, 189)]:
                    for tolerance in (0, 31.75, 32, 128, 255):
                        yield [wand(x, y, tolerance=tolerance, **args)]
                    yield [wand(x, y, antiAlias=False, **args)]
                for size in (3, 5, 11, 31, 51, 101):
                    for x, y in [(1, 0), (79, 5), (255, 255)]:
                        yield [wand(x, y, sampleSize=size, mode='add', **args)]
            else:
                for mode in ('subtract', 'add', 'intersect'):
                    for aa in (True, False):
                        yield [wand(4, 3, mode=mode, antiAlias=aa, **args)]
                yield [wand(32, 4, mode='subtract', **args)]
                yield [wand(75, 4, mode='add', **args), wand(68, 5, mode='intersect', **args)]
    yield [wand(8, 7)]


def fixture(folder):
    color_layers(folder)
    groups = []
    for seed, source in enumerate([[box(100, 100, 4, 4)],
                                   soft(3.25)+[box(2, 0, 7, 11, 1), box(12, 0, 12, 11, 1)]]):
        steps = []
        for batch in [[]]+list(cases(seed)):
            name = str(len(groups)) if batch else f'seed{seed}'
            if batch:
                groups.append((seed, batch))
            steps += [dict(op='open', path='input.psd')]+source+batch+[
                dict(op='layer.layerMask.revealSelection'), dict(op='save', path=name+'.psd')]
            if len(steps) >= 260:
                run(folder, steps, 0)
                steps = []
        if steps:
            run(folder, steps, 0)
    (folder/'modify.json').write_text(json.dumps(groups))


def compare(folder):
    compare_masks(folder, 'Magic Wand')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'modify', 'engine-core')
        compare(folder)
