"""Compare every PSD ink and alpha sample against PhotoCraft's paint engine."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from check_fx import oracle
from check_inks import source
from check_layer_warp import run


def cases():
    rect = [dict(op='select.rect', x=38, y=23, width=68, height=57)]
    for channel in (None, 1, 4, 5):
        target = [] if channel is None else [dict(op='channel.target', channel=channel)]
        for color in ('#000000','#ffffff','#ff0000','#00ff00','#0000ff','#404040','#c080ff'):
            for percent in (100,50,37.4):
                yield 'mixed', target + (rect if percent != 100 else []) + [
                    dict(op='edit.fill', color=color, opacity=percent)]
        for contents in ('foreground','background','gray','black','white'):
            yield 'mixed', target + [dict(op='edit.fill', contents=contents)]
        for mode in ('multiply','screen','overlay','hardLight','difference','exclusion','lighten','darken'):
            yield 'mixed', target + rect + [dict(op='edit.fill', color='#7a3bc1', mode=mode, opacity=71)]
    for channel in (1,4,5,None):
        src = 'rgb' if channel is None else 'mixed'
        target = [dict(op='image.mode.multichannel')] if channel is None else [dict(op='channel.target',channel=channel)]
        for points in ([[72.5,45.5]], [[30.5,12.5],[130.5,80.5]], [[-5,13],[65,50],[147,22]]):
            for size,hardness,opacity,color in ((25,1,1,'#000000'),(19,.4,.6,'#c080ff'),
                                                 (4,.7,.8,'#ff0000'),(1,1,1,'#ffffff')):
                yield src, target + [dict(op='paint.stroke',points=points,size=size,hardness=hardness,
                                           opacity=opacity,color=color)]
        for erase in (False,True):
            yield src, target + rect + [dict(op='paint.stroke',points=[[15,12],[112,62]],size=37,
                                             hardness=.23,opacity=.76,flow=.56,spacing=.18,erase=erase)]
    for channel in (0,3,4,5):
        clip = [dict(op='channel.target',channel=channel),
                dict(op='select.rect',ellipse=True,antiAlias=True,x=36,y=21,width=87,height=62)]
        for mode in ('normal','multiply','screen','difference'):
            yield 'mixed', clip + [dict(op='edit.fill',color='#c080ff',opacity=66.5,mode=mode)]
        for smooth in (False,0,.1,.4):
            yield 'mixed', clip + [dict(op='paint.stroke',points=[[18,21],[60,63],[88,31],[137,70]],
                                        size=23,hardness=.5,opacity=.9,color='#2055aa',seed=42,smoothing=smooth)]
    yield 'mixed', [dict(op='paint.stroke',points=[[11,11],[162,78]],size=28,hardness=.2,erase=True)]


def fixture(folder):
    jobs = list(cases())
    for name in ('mixed','rgb'):
        (folder/f'{name}.psd').write_bytes(source(name,0))
    (folder/'cases.json').write_text(json.dumps(jobs))
    for i, (name, steps) in enumerate(jobs):
        replies = run(folder, [dict(op='open',path=name+'.psd'),*steps,dict(op='save',path=f'{i}.psd'),
                               dict(op='save',path=f'{i}.png')])
        (folder/f'{i}.json').write_text(json.dumps(replies))


def compare(folder):
    peak = 0
    for i, (_, steps) in enumerate(cases()):
        want = (folder/f'{i}.raw').read_bytes()
        got = (folder/f'{i}.psd').read_bytes()[-len(want):]
        assert got == want, (i,steps)
        assert json.loads((folder/f'{i}.reply').read_text()) == json.loads((folder/f'{i}.json').read_text()), i
        actual = Image.open(folder/f'{i}.png').convert('RGB')
        expected = Image.frombytes('RGB', actual.size, (folder/f'{i}.rgb').read_bytes())
        delta = max(v for _,v in ImageChops.difference(actual,expected).getextrema())
        peak = max(peak,delta)
        assert delta <= 1, (i,delta)
    print(f'PhotoCraft: {i+1} ink paint workflows, exact samples and replies, peak RGB delta {peak}')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'ink_paint','engine-paint')
        compare(folder)
