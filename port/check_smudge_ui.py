"""Compare pressure and timestamped SDL drags with PhotoCraft batch commits."""
import json
from pathlib import Path
import shutil
import tempfile

from check_fx import oracle, root
from check_press_extent import records
from check_split import samples


def fixture(folder):
    shutil.copyfile(root/'test-artifacts/smudge-base.psd',folder/'base.psd')
    jobs = []
    for speed in (False,True):
        config = dict(size=23,hardness=.65,spacing=.1,spacingEnabled=not speed,pressureSize=True)
        points = [[46.5,80.5,.5,0,0,0,0],[112.5,65.5,1,0,0,0,16],[176.5,88.5,.75,0,0,0,40]]
        jobs.append((['base'],[dict(op='tools.setBrush',brush=config),
                               dict(op='paint.smudge',points=points,strength=83)]))
    (folder/'cases.json').write_text(json.dumps(jobs))


def compare(folder):
    for i in range(2):
        actual = root/f'test-artifacts/smudge-{i}.psd'
        ref = folder/f'{i}-0.ref.psd'
        assert samples(actual) == samples(ref), (i,'merged')
        assert records(actual) == records(ref), (i,'layers')
    assert samples(folder/'0-0.ref.psd') != samples(folder/'1-0.ref.psd')
    print('Smudge SDL: distance and speed pressure strokes match merged and layer samples')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
