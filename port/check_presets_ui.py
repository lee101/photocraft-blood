"""Compare SDL factory picker strokes with a fresh PhotoCraft session per preset."""
import json
from pathlib import Path
import shutil
import tempfile

from check_fx import oracle, root
from check_presets import factory
from check_press_extent import records
from check_split import samples


def fixture(folder):
    shutil.copyfile(root/'test-artifacts/preset-base.psd',folder/'base.psd')
    jobs = []
    for name in factory():
        steps = [dict(op='tools.setBrush',size=19),dict(op='tools.setBrush',preset=name),
                 dict(op='paint.stroke',points=[[107.5,76.5],[128.5,84.5]],color='#5429cd',seed=0)]
        jobs.append((['base'],steps))
    assert len(jobs) == 39
    (folder/'cases.json').write_text(json.dumps(jobs))


def compare(folder):
    failed = []
    for i,name in enumerate(factory()):
        actual = root/f'test-artifacts/preset-{i}.psd'
        ref = folder/f'{i}-0.ref.psd'
        if samples(actual) != samples(ref) or records(actual) != records(ref):
            failed.append(name)
    assert not failed, failed
    print('39 SDL factory brush strokes matched merged and layer samples')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
