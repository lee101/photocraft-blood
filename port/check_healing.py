"""Healing Brush: sampled texture, boundaries, slots and PSD exchange."""
from pathlib import Path
import tempfile

import check_clone_stamp
import check_magic_eraser
import check_split
from check_fx import oracle


def cases():
    for files,steps,n in check_clone_stamp.cases():
        job = []
        for cmd in steps:
            if cmd['op'] == 'paint.cloneStamp':
                cmd = dict(cmd,op='paint.healingBrush')
                if cmd.get('mode') == 'behind':
                    cmd['mode'] = 'replace'
            job.append(cmd)
        yield files,job,n
    for name in ('alpha','opaque','stack','strip'):
        heal = dict(op='paint.healingBrush',points=[[6.5,5.5],[28,22],[41.5,19.5]],
                    source=[18,15],size=22,flow=49,hardness=73,opacity=72)
        for opts in (dict(size=1),dict(size=3),dict(size=65),dict(size=110),
                     dict(source=[0,0]),dict(mode='replace'),dict(aligned=True),
                     dict(points=[[1,0.5],[1,18]]),dict(points=[[67.5,40],[56,33]]),
                     dict(mode='lighten'),dict(mode='color'),dict(mode='luminosity'),
                     dict(mode='multiply',sampleLayer='all',ignoreAdjustments=True),
                     dict(opacity=10,flow=9),dict(sampleLayer='all',size=30)):
            yield [name],[dict(heal,**opts)],1
        pick = dict(op='cloneSource.set',source=[14,17])
        aligned = dict(op='paint.healingBrush',aligned=True,points=[[39,23]],size=19)
        yield [name],[pick,aligned,dict(aligned,points=[[46,30]]),dict(op='cloneSource.list')],1
        texture = dict(op='paint.healingBrush',sourceMode='pattern',size=15,hardness=82,
                       points=[[23.5,15.5],[41,27]])
        for tile in ('Checkerboard','Diagonal Lines','Dots','Grid','Bricks','Weave','Paper Noise'):
            for opts in ({},dict(aligned=True),dict(mode='replace'),dict(phase=[-2.25,1.5]),
                         dict(mode='multiply',sampleLayer='all')):
                yield [name],[dict(texture,pattern=tile,**opts)],1
        yield [name],[pick,texture,dict(op='cloneSource.list')],1
    for size in (100,300,600):
        yield ['large'],[dict(op='paint.healingBrush',size=size,sourceMode='pattern',
                              pattern='Bricks',points=[[400.5,300.5]])],1
    yield ['large'],[dict(op='paint.healingBrush',size=96,sourceMode='pattern',
                          pattern='Weave',points=[[0,0],[200,60],[511,302],[725,475]])],1


def fixture(folder):
    check_magic_eraser.inputs(folder)
    check_split.run(folder,[dict(op='save',path='large.psd')])
    check_split.fixture(folder,cases)


def compare(folder):
    check_clone_stamp.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
