"""Compare the canvas region of lasso selections with pinned PhotoCraft."""
import json
import math
import subprocess
from pathlib import Path
import tempfile

from check_fx import binary, oracle
from check_match import color_layers, compare as compare_masks
from check_trace import soft


def cases():
    loop = [[50, 48], [164, 48], [164, 151], [50, 151]]
    outlines = [
        loop, loop*2,
        [[1.125, 12.5], [123.75, 11], [210, 199.5], [60, 151]],
        [[-48.2, 93], [166.7, -10], [199.5, 283], [-6, 114]],
        [[15, 15], [220, 212], [23, 200], [247, 21]],
        [[7, 15], [7, 15], [190, 105], [17, 19], [72, 241]],
        [[129 + math.cos(i*4*math.pi/7)*114, 124 + math.sin(i*4*math.pi/7)*114]
         for i in range(7)],
        [[128 + math.cos(i*math.pi/360)*96, 128 + math.sin(i*math.pi/360)*80]
         for i in range(720)],
    ]
    for points in outlines:
        for aa in (True, False):
            for mode in ('replace', 'add', 'subtract', 'intersect'):
                yield [dict(op='select.lasso', points=points, mode=mode,
                            antiAlias=aa, polygonal=True, clipToCanvas=True)]
            for feather in (0.2, 0.5, 1, 3.25, 4.1, 8, 20, 50, 100, 250):
                yield [dict(op='select.lasso', points=points, antiAlias=aa, feather=feather)]
    yield [dict(op='select.lasso', points=loop[:2], polygonal=True, mode='add')]
    yield [dict(op='select.lasso', points=outlines[3])]
    yield [dict(op='select.lasso', points=[[3, 0], [3.25, 0], [3.25, 128], [3, 128]])]
    yield [dict(op='select.lasso', points=loop[:2], polygonal=True),
           dict(op='select.lasso', points=loop, mode='subtract'),
           dict(op='select.lasso', points=loop, mode='intersect'),
           dict(op='select.lasso', points=loop, mode='add')]
    for points in outlines:
        yield [dict(op='select.lasso', points=points),
               dict(op='select.lasso', points=outlines[6], mode='add', feather=1.75)]


def fixture(folder, variants=cases):
    color_layers(folder)
    groups = []
    steps = []
    replies = []

    def run():
        job = dict(width=256, height=256, commands=steps, background=0)
        (folder/'job.json').write_text(json.dumps(job))
        result = subprocess.run([binary, '--script', 'job.json'], cwd=folder,
                                text=True, stdout=subprocess.PIPE, check=True)
        replies.extend(json.loads(s) for s in result.stdout.splitlines() if s.startswith('{') or s == 'null')

    for batch in [[]]+list(variants()):
        name = str(len(groups)) if batch else 'seed0'
        if batch:
            groups.append((0, batch))
        steps += [dict(op='open', path='input.psd')]+soft(3.25)+batch+[
            dict(op='layer.layerMask.revealSelection'), dict(op='save', path=name+'.psd')]
        if len(steps) >= 250:
            run()
            steps = []
    if steps:
        run()
    (folder/'modify.json').write_text(json.dumps(groups))
    (folder/'replies.json').write_text(json.dumps(replies))


def compare(folder, label='Lasso'):
    compare_masks(folder, label)
    actual = json.loads((folder/'replies.json').read_text())
    groups = json.loads((folder/'modify.json').read_text())
    offset = 0
    for i, (_, commands) in enumerate(groups):
        expected = json.loads((folder/f'{i}.report').read_text())
        batch = actual[offset:offset+len(commands)]
        assert batch == expected, (i, batch, expected)
        offset += len(commands)
    assert offset == len(actual)
    print(f'PhotoCraft: {offset} {label} replies exact')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'modify', 'engine-core')
        compare(folder)
