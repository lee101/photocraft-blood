"""RGB component targeting, editing and merged channel extraction."""
import json
from pathlib import Path
import tempfile

from psd_tools import PSDImage
import check_channels as channels
from check_fx import oracle
from check_layer_warp import run


def cases():
    listing = dict(op='channel.list')
    select = dict(op='select.rect',x=20,y=10,width=90,height=68,ellipse=True,antiAlias=True)
    stroke = dict(op='paint.stroke',points=[[15,18],[138,66]],size=26,hardness=.4)
    names = ('red','green','blue')
    for i,name in enumerate(names):
        target = dict(op='channel.target',channel=name)
        yield 'rgb',[target,dict(op='select.loadSelection',channel='targeted'),dict(op='select.saveSelection'),listing]
        quick = dict(op='select.editInQuickMaskMode')
        yield 'rgb',[target,quick,listing,quick,listing]
        yield 'rgb',[dict(target,extend=True),listing]
        for ref in (name,dict(color=i),dict(color=name),dict(colors=[i])):
            yield 'rgb',[dict(target,channel=ref),listing,dict(target,channel='composite'),listing]
        for other in names:
            extend = dict(target,channel=other,extend=True)
            eye = dict(op='channel.setVisible',channel=other)
            yield 'rgb',[target,listing,extend,listing,extend,listing]
            yield 'rgb',[target,eye,listing,dict(op='channel.toggleColors'),listing,eye,listing]
        for invert in (True,False):
            copy = dict(op='channel.duplicate',channel=name,invert=invert)
            yield 'rgb',[target,copy,copy,listing]
            for op in ('new','add','subtract','intersect'):
                load = dict(op='select.loadSelection',channel=name,invert=invert,operation=op)
                yield 'rgb',[select,load,dict(op='select.saveSelection'),listing]
    for group in ([0],[1],[2],[0,1],[2,0],[2,1],[0,1,2]):
        target = dict(op='channel.target',colors=group)
        for explicit in [dict(color=group[0]),dict(colors=group)]:
            for paint in [dict(op='edit.fill',color='#9ab1c4',opacity=74),dict(stroke,color='#c344fe')]:
                yield 'rgb',[dict(paint,target=explicit),listing]
                yield 'rgb',[dict(op='channel.target',channel='blue'),select,dict(paint,target=explicit),listing]
        for selection in ([],[select]):
            for color in ('#ff0000','#4288c4','#00ff00','#1194fe'):
                for paint in (dict(op='edit.fill',color=color,opacity=65),dict(stroke,color=color),
                              dict(stroke,color=color,opacity=.45,flow=.7,seed=43)):
                    yield 'rgb',[target,listing,*selection,paint,listing]
            for paint in (dict(op='edit.fill',contents='foreground',opacity=50),
                          dict(op='edit.fill',contents='background'),dict(stroke,erase=True)):
                yield 'rgb',[target,*selection,paint,listing]
        for mode in ('multiply','screen','overlay','difference','darken','lighten'):
            yield 'rgb',[target,dict(op='edit.fill',color='#4187a3',mode=mode,opacity=71),listing]
        yield 'rgb',[target,dict(stroke,color='#82418c'),dict(op='channel.duplicate',channel=names[group[0]]),listing]


def fixture(folder,workflows=cases):
    channels.fixture(folder,workflows)
    # Have the same pinned engine decode and export the Blood-written
    # files too, independent of our Python PSD sample inspection.
    jobs = list(workflows())
    reopen = [(str(i),[]) for i in range(len(jobs))]
    (folder/'cases.json').write_text(json.dumps(jobs+reopen))


def compare(folder,workflows=cases):
    jobs = list(workflows())
    for i,(_,steps) in enumerate(jobs):
        want = json.loads((folder/f'{i}.reply').read_text())
        got = json.loads((folder/f'{i}.json').read_text())
        assert channels.same(want,got), (i,steps,want,got)
        raw = (folder/f'{i}.raw').read_bytes()
        reference = PSDImage.open(folder/f'{i}.ref.psd')
        reopened = PSDImage.open(folder/f'{len(jobs)+i}.ref.psd')
        assert reference.color_mode == reopened.color_mode
        assert (folder/f'{len(jobs)+i}.raw').read_bytes() == raw, (i,'PhotoCraft import extras')
        if reference.color_mode == 7:
            assert raw
            rgb = b''
        else:
            assert reference.color_mode == 3
            ref = reference.topil().convert('RGB')
            back = reopened.topil().convert('RGB')
            assert back.tobytes() == ref.tobytes(), (i,'PhotoCraft import RGB')
            rgb = b''.join(plane.tobytes() for plane in ref.split())
        run(folder,[dict(op='open',path=f'{i}.ref.psd'),dict(op='save',path=f'{i}.import.psd')])
        for ext in ('psd','import.psd'):
            data = (folder/f'{i}.{ext}').read_bytes()
            assert data.endswith(rgb+raw), (i,ext,steps)
    print(f'PhotoCraft: {i+1} RGB component workflows, exact merged and extra planes both ways')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'channels','engine-paint')
        compare(folder)
