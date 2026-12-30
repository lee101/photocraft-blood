"""Channels panel: compare engine replies, PSD resources and every stored sample."""
import json
import math
from pathlib import Path
import subprocess
import tempfile

from psd_tools import PSDImage
from check_fx import binary, oracle
from check_inks import source
from check_layer_warp import run


def cases():
    a = dict(op='select.rect',x=20,y=10,width=90,height=68,ellipse=True,antiAlias=True)
    b = dict(op='select.rect',x=32,y=18,width=80,height=63,ellipse=True,antiAlias=True)
    listing = dict(op='channel.list')
    for src, first in [('rgb',0),('mixed',6),('mono',1)]:
        for indicates in ('masked','selected'):
            for fill in ('black','white','selection','empty'):
                yield src,[a,dict(op='channel.new',fill=fill,indicates=indicates,color='#2c66bc',opacity=31),
                           listing,dict(op='channel.duplicate',channel=first,invert=True),
                           dict(op='channel.duplicate',channel=first+1),listing]
            for op in ('replace','add','subtract','intersect'):
                save = dict(op='select.saveSelection',name='Matte ü',indicates=indicates)
                yield src,[a,save,b,dict(op='select.saveSelection',channel='Matte ü',operation=op),listing]
                yield src,[a,save,b,dict(op='select.loadSelection',channel=first,operation=op),
                           dict(op='select.saveSelection'),listing]
        for from_sel in (True,False):
            yield src,[a,dict(op='channel.newSpot',fromSelection=from_sel,color='#bc3f2e',solidity=65),
                       dict(op='channel.newSpot'),listing,dict(op='channel.target',channel=first),
                       dict(op='channel.move',channel=first,to=first+1),listing,
                       dict(op='channel.delete',channel=first),listing]
        for kind in ('selected','masked','spot'):
            yield src,[a,dict(op='channel.new',fill='selection'),
                       dict(op='channel.options',channel=first,name='海',indicates=kind,color='#2ecb22',solidity=78),
                       dict(op='channel.rename',channel='海',name='A'),
                       dict(op='channel.setVisible',channel=first,visible=False),
                       dict(op='channel.setVisible',channel=first),listing]
    for kind in ('channel.new','channel.newSpot'):
        for color in ('#00ff00','#ff0000','#4288c4','#915628'):
            target = [dict(op=kind),dict(op='channel.target',channel=0)]
            for paint in (dict(op='edit.fill',opacity=65,color=color),
                          dict(op='paint.stroke',points=[[15,18],[138,66]],size=26,hardness=.4,color=color)):
                yield 'rgb',target+[paint,listing]
    for index in range(6):
        for dest in (0,2,5,99):
            yield 'mixed',[dict(op='channel.target',channel=index),dict(op='channel.move',channel=index,to=dest),
                           listing,dict(op='channel.delete'),listing]
        for op in ('replace','add','subtract','intersect'):
            yield 'mixed',[a,dict(op='select.saveSelection',channel=index,operation=op),listing]
        yield 'mixed',[dict(op='select.loadSelection',channel=index,invert=True),
                       dict(op='select.saveSelection'),listing]


def fixture(folder, workflows=cases):
    jobs = list(workflows())
    for name in ('rgb','mixed','mono'):
        (folder/f'{name}.psd').write_bytes(source(name,0))
    (folder/'cases.json').write_text(json.dumps(jobs))
    for i, (name, steps) in enumerate(jobs):
        commands = [dict(op='open',path=name+'.psd'),*steps,dict(op='save',path=f'{i}.psd')]
        (folder/'job.json').write_text(json.dumps(dict(width=32,height=32,commands=commands)))
        result = subprocess.run([binary,'--script','job.json'],cwd=folder,text=True,check=True,stdout=subprocess.PIPE)
        replies = [json.loads(line) for line in result.stdout.splitlines() if line == 'null' or line.startswith('{')]
        (folder/f'{i}.json').write_text(json.dumps(replies))


def same(a,b):
    if isinstance(a,dict):
        return isinstance(b,dict) and a.keys()==b.keys() and all(same(v,b[k]) for k,v in a.items())
    if isinstance(a,list):
        return isinstance(b,list) and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    if isinstance(a,float):
        return math.isclose(a,b,abs_tol=1e-6)
    return a==b


def compare(folder, workflows=cases):
    rgb = source('rgb',0)[-3*173*101:]
    for i, (src,steps) in enumerate(workflows()):
        want = json.loads((folder/f'{i}.reply').read_text())
        got = json.loads((folder/f'{i}.json').read_text())
        assert same(want,got), (i,steps)
        raw = (folder/f'{i}.raw').read_bytes()
        if src == 'rgb':
            assert (folder/f'{i}.psd').read_bytes().endswith(rgb+raw), (i,'base RGB')
        assert raw and (folder/f'{i}.psd').read_bytes().endswith(raw), (i,'planes')
        run(folder,[dict(op='open',path=f'{i}.ref.psd'),dict(op='save',path=f'{i}.import.psd')])
        assert (folder/f'{i}.import.psd').read_bytes().endswith(raw), (i,'reference import')
        display = PSDImage.open(folder/f'{i}.ref.psd').image_resources.get_data(1077).tobytes()
        for ext in ('psd','import.psd'):
            doc = PSDImage.open(folder/f'{i}.{ext}')
            assert doc.image_resources.get_data(1077).tobytes() == display, (i,ext,'display')
            assert [n.rstrip(chr(0)) for n in doc.image_resources.get_data(1045)] == [r['name'] for r in want[-1]['alpha']], i
    print(f'PhotoCraft: {i+1} channel workflows, matching replies, exact PSD planes both ways')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'channels','engine-paint')
        compare(folder)
