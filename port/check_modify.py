"""Compare Select > Modify masks directly to pinned PhotoCraft engine-core."""
import json
from pathlib import Path
import tempfile

from PIL import Image
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_trace import box, soft


def modify(op, r, bounds=False):
    cmd = dict(op='select.modify.'+op, radius=r)
    if op != 'border':
        cmd['applyAtCanvasBounds'] = bounds
    return cmd


def cases(seed):
    if seed == 0:
        for op in ('contract', 'smooth'):
            yield [modify(op, 500)]
        yield [modify('feather', 1000)]
        yield [modify('feather', 1000, True)]
    yield [modify('expand', 500)]
    yield [modify('border', 200)]
    for op in ('expand', 'contract', 'smooth'):
        for radius in (1, 2, 3, 6.75, 15):
            yield [modify(op, radius)]
        yield [modify(op, 5, True)]
    for radius in (1, 2, 3, 7, 20, 21, 4.5):
        yield [modify('border', radius)]
    for radius in (0.1, 0.2, 0.5, 1, 2.75, 6, 20, 35):
        yield [modify('feather', radius)]
    yield [modify('feather', 5, True)]
    yield [modify('feather', 2), modify('expand', 7), modify('smooth', 4)]
    yield [modify('border', 6), modify('contract', 1), modify('feather', 1.5)]


def fixture(folder):
    seeds = [[box(0, 0, 256, 256)], [box(55, 33, 135, 183)], [box(0, 0, 161, 92)],
             [box(0, 37, 243, 212, oval=True), box(47, 71, 97, 55, 2), box(24, 24, 20, 20, 1)],
             soft(0), soft(3.25)]
    Image.new('RGBA', (256, 256), '#a83b12').save(folder/'ink.png')
    base = [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png'),
            dict(op='save', path='input.psd')]
    run(folder, base, background=0)
    groups = []
    for seed, source in enumerate(seeds):
        ops = []
        for batch in [[]]+list(cases(seed)):
            name = str(len(groups)) if batch else f'seed{seed}'
            if batch:
                groups.append((seed, batch))
            ops += [dict(op='open', path='input.psd')]+source+batch+[
                dict(op='layer.layerMask.revealSelection'), dict(op='save', path=name+'.psd')]
        run(folder, ops, background=0)
    (folder/'modify.json').write_text(json.dumps(groups))


def compare(folder):
    groups = json.loads((folder/'modify.json').read_text())
    failures = []
    exact = 0
    for i, (seed, ops) in enumerate(groups):
        output = PSDImage.open(folder/f'{i}.psd')[-1].mask.topil().tobytes()
        expected = (folder/f'{i}.gray').read_bytes()
        assert len(output) == len(expected) == 65536
        tolerance = int(any(cmd['op'].endswith(('border', 'feather')) for cmd in ops))
        err = max(abs(a-b) for a, b in zip(output, expected))
        exact += err == 0
        if err > tolerance:
            failures.append((i, seed, ops, err))
    assert not failures, failures
    print(f'PhotoCraft: {exact}/{len(groups)} GRAY8 selections byte-exact; remaining border/feather within one level')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'modify', 'engine-core')
        compare(folder)
