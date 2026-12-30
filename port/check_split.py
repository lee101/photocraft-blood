"""Compare tab order, replies and all PSD planes in both directions."""
import json
from pathlib import Path
import subprocess
import tempfile

from psd_tools import PSDImage

from check_channels import same
from check_fx import binary, oracle
from check_inks import source


def cases():
    split = dict(op='channel.split')
    merge = dict(op='channel.merge')
    listing = dict(op='channel.list')
    activate = dict(op='document.activate', document=0)
    select = dict(op='select.rect', x=13, y=16, width=114, height=65, ellipse=True, antiAlias=True)
    for method in range(4):
        yield [f'rgb{method}'], [split, listing, activate], 3
        yield [f'rgb{method}'], [split, merge, listing], 1
        yield [f'g{method}', 'g0', 'g2'], [merge], 1
    for order in ([0,2,1], [1,0,2], [2,0,1], [2,1,0]):
        yield ['rgb0'], [split, dict(merge, documents=order)], 1
    yield ['rgb1'], [dict(split, closeOriginal=False), merge], 2
    yield ['rgb1'], [split, dict(op='document.activate', offset=-4), listing,
                     dict(activate, document={'index':3})], 3
    for extra in (dict(op='channel.new', fill='selection'),
                  dict(op='channel.newSpot', name='Varnish', color='#623099', solidity=0.7)):
        start = [select, extra, split]
        yield ['rgb0'], start, 4
        yield ['rgb0'], start+[merge], 2
        yield ['rgb0'], start+[dict(merge, documents=[2,0,1,3]), listing], 1
    for color in ('#4288c4', '#fc3189', '#ff0000', '#ffffff', '#000000'):
        for paint in (dict(op='edit.fill', color=color),
                      dict(op='paint.stroke', points=[[15,18],[138,66]], size=17, color=color, seed=1)):
            yield ['rgb0'], [split, activate, paint, listing, merge], 1
    yield ['rgb0'], [split, dict(op='paint.stroke', points=[[14,20],[71,52]], erase=True)], 3
    yield ['g1'], [select, dict(op='channel.new',fill='selection'), split], 2
    yield ['g2','rgb0','g1','g3','g0'], [dict(merge,documents=[4,2,3,0]),listing], 2
    yield ['rgb0','rgb1'], [activate, split, merge], 2
    yield ['rgb0'], [split, dict(merge,documents=[2,1,0]), split, merge], 1
    yield ['g2','g0','g1','g3','g2'], [dict(merge,documents=[1,3,0,4,2]),listing], 1


def run(folder, commands):
    (folder/'job.json').write_text(json.dumps(dict(commands=commands)))
    p = subprocess.run([binary, '--script', 'job.json'], cwd=folder, capture_output=True, text=True)
    assert not p.returncode, (commands,p.stdout,p.stderr)
    return [json.loads(line) for line in p.stdout.splitlines() if line.startswith('{')]


def fixture(folder, workflows=cases):
    for method in range(4):
        (folder/f'rgb{method}.psd').write_bytes(source('rgb',method))
        mono = source('mono',method)
        end = 34 + int.from_bytes(mono[30:34], 'big')
        (folder/f'g{method}.psd').write_bytes(mono[:24]+b'\0\1'+bytes(8)+mono[end:])
    jobs = []
    reopen = []
    for i,(files,steps,n) in enumerate(workflows()):
        jobs.append((files,steps))
        commands = [dict(op='open',path=f'{f}.psd') for f in files]+steps
        for j in range(n):
            name = f'{i}-{j}'
            commands += [dict(op='document.activate',document=j),dict(op='save',path=name+'.psd')]
            reopen.append(([name],[dict(op='channel.list')]))
        replies = run(folder,commands)
        assert replies[-n:] == [dict(document=j) for j in range(n)]
        (folder/f'{i}.actual').write_text(json.dumps(replies[:-n]))
    (folder/'cases.json').write_text(json.dumps(jobs+reopen))


def samples(path):
    psd = PSDImage.open(path)
    record = psd._record
    return psd.size, psd.color_mode, psd.depth, psd.channels, record.image_data.get_data(record.header)


def compare(folder, workflows=cases, normalize=None, reopen_refs=None, differences=None):
    jobs = list(workflows())
    idx = len(jobs)
    for i,(_,steps,n) in enumerate(jobs):
        expected = [v for v in json.loads((folder/f'{i}.reply').read_text()) if v is not None]
        actual = json.loads((folder/f'{i}.actual').read_text())
        if normalize:
            expected,actual = normalize(expected),normalize(actual)
        assert same(expected,actual), (i,steps,expected,actual)
        assert not (folder/f'{i}-{n}.ref.psd').exists()
        for j in range(n):
            name = f'{i}-{j}'
            ref = name+'.ref.psd'
            state = run(folder,[dict(op='open',path=ref),dict(op='channel.list'),
                                dict(op='save',path=name+'.import.psd')])
            reopened = json.loads((folder/f'{idx}.reply').read_text())
            assert same(reopened,state), (i,j,reopened,state)
            baseline = samples(folder/ref)
            for f in (name+'.psd',name+'.import.psd',f'{idx}-0.ref.psd'):
                if f == name+'.import.psd' and reopen_refs and name in reopen_refs:
                    # A live floating setting can be rounded to a byte by PSD.
                    # Compare BOTH reopens with Rust reopening its own output.
                    baseline = samples(folder/reopen_refs[name])
                got = samples(folder/f)
                assert got[:4] == baseline[:4], (f,got[:4],baseline[:4])
                for k,(a,b) in enumerate(zip(got[4],baseline[4],strict=True)):
                    errors = [x-y for x,y in zip(a,b,strict=True) if x != y]
                    if errors:
                        detail = (i,steps,f,k,len(errors),min(errors),max(errors))
                        if differences is None:
                            raise AssertionError(detail)
                        differences.append(detail)
            idx += 1
    if differences:
        failed = sorted({d[0] for d in differences})
        print(f'{len(jobs)-len(failed)}/{len(jobs)} workflows exact; merged image differences: {failed}')
        return
    print(f'{len(jobs)} workflows; {idx-len(jobs)} documents exact in both directions')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
