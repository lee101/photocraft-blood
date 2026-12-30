"""Compare SDL Clone Stamp drags and aligned or transformed second clicks."""
import json
from pathlib import Path
import shutil
import tempfile

from check_fx import oracle, root
from check_press_extent import records
from check_split import samples


def fixture(folder):
    shutil.copyfile(root/'test-artifacts/clone-base.psd',folder/'base.psd')
    dot = dict(op='paint.cloneStamp',points=[[157.5,74.5]],source=[46.5,58.5],
               size=21,hardness=68,opacity=79,seed=0)
    commands = [dict(dot,points=[[59.5,64.5],[119.5,69.5],[157.5,74.5]]),
                dict(dot,anchor=[59.5,64.5]),
                dict(dot,aligned=False,flipH=True,rotation=15,scale=[110,110])]
    jobs = [(['base'],[c]) for c in commands]
    shutil.copyfile(root/'test-artifacts/clone-target.psd',folder/'target.psd')
    jobs.append((['base','target'],[dict(op='cloneSource.set',source=[46.5,58.5],document=0),
                                   dict(op='paint.cloneStamp',points=[[110.5,68.5]],size=21,
                                        hardness=68,opacity=79,seed=0)]))
    (folder/'cases.json').write_text(json.dumps(jobs))


def compare(folder):
    for i in range(4):
        actual = root/f'test-artifacts/clone-{i}.psd'
        ref = folder/f'{i}-{int(i==3)}.ref.psd'
        assert samples(actual) == samples(ref), (i,'merged')
        assert records(actual) == records(ref), (i,'layers')
    print('4 SDL Clone Stamp workflows matched merged and layer samples')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
