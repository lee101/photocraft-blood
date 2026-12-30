"""Check sampled drag preview and Healing Brush results against PhotoCraft."""
import json
from pathlib import Path
import shutil
import tempfile

from check_fx import oracle, root
from check_press_extent import records
from check_split import samples


def fixture(folder):
    for name,path in [('base','clone-base'),('target','heal-target')]:
        shutil.copyfile(root/f'test-artifacts/{path}.psd',folder/f'{name}.psd')
    drag = dict(op='paint.healingBrush',source=[46.5,58.5],size=21,hardness=68,opacity=79,seed=0,
                points=[[59.5,64.5],[119.5,69.5],[157.5,74.5]])
    pattern = dict(drag,sourceMode='pattern',pattern='Bricks')
    del pattern['source']
    cmds = [drag,dict(drag,mode='replace'),dict(drag,mode='multiply'),pattern]
    jobs = [(['base'],[c]) for c in cmds]
    jobs.append((['base','target'],[dict(op='cloneSource.set',source=[68.5,58.5],document=0),
                                   dict(op='paint.healingBrush',points=[[110.5,68.5]],size=21,
                                        hardness=68,opacity=79,seed=0,aligned=True)]))
    jobs.append((['base'],[dict(drag,op='paint.cloneStamp')]))
    (folder/'cases.json').write_text(json.dumps(jobs))


def compare(folder):
    assert samples(root/'test-artifacts/heal-4.psd') != samples(root/'test-artifacts/heal-target.psd')
    for i in range(6):
        name = 'preview' if i == 5 else str(i)
        actual = root/f'test-artifacts/heal-{name}.psd'
        ref = folder/f'{i}-{int(i==4)}.ref.psd'
        assert samples(actual) == samples(ref), (i,'merged')
        assert records(actual) == records(ref), (i,'layers')
    print('5 SDL Healing Brush strokes and sampled texture preview matched merged and layer samples')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
