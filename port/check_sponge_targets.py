"""Sponge on masks, extra channels and signed layer extents."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_mixer_masks
import check_split
from check_fx import oracle
from check_press_extent import FRAMES
from check_press_layers import psd


def cases():
    for name,start,target,finish in check_mixer_masks.targets():
        for mode in ('desaturate','saturate'):
            cmd = dict(op='paint.sponge',mode=mode,flow=50,size=17,hardness=70,
                       points=[[1,2],[33,8],[50,11]],target=target)
            for c in (cmd,dict(cmd,vibrance=False),dict(cmd,flow=100),
                      dict(cmd,opacity=65),dict(cmd,smoothing=False)):
                yield [name],start+[c]+finish,1
    for mode in (3,4,1,9):
        for i,(x,y,w,h) in enumerate(FRAMES):
            for stack in range(1 if mode == 9 else 2):
                dot = dict(op='paint.sponge',size=19,hardness=60,seed=41,
                           points=[[x+w/2,y+h/2]],flow=50)
                drag = dict(dot,points=[[-11,-5,.4],[19,19,.7],[63,36,.6],[80,54,.9]])
                for c in (dot,drag,dict(drag,mode='saturate'),dict(drag,smoothing=28),
                          dict(drag,smoothing=False),dict(drag,flow=49,opacity=30,spacing=21)):
                    yield [f'b{mode}_{i}_{stack}'],[c],1


def fixture(folder,workflows=cases):
    check_mixer_masks.inputs(folder)
    check_brush_extent.inputs(folder)
    for mode in (1,9):
        for i,frame in enumerate(FRAMES):
            for stack in range(1 if mode == 9 else 2):
                layers = [(b'norm',255,False,True)]*stack + [(b'norm',255,True,True)]
                raw = psd(layers,colors=1 if mode == 1 else 3,frames={stack:frame})
                (folder/f'b{mode}_{i}_{stack}.psd').write_bytes(raw[:25]+bytes([mode])+raw[26:])
    check_split.fixture(folder,workflows)


def compare(folder,workflows=cases):
    check_split.compare(folder,workflows)
    jobs = list(workflows())
    from check_press_extent import records
    for i,(names,steps,_) in enumerate(jobs):
        read = check_mixer_masks.masks if any(s.get('target') == 'mask' for s in steps) else records
        ref = read(folder/f'{i}-0.ref.psd')
        for path in (f'{i}-0.psd',f'{i}-0.import.psd',f'{len(jobs)+i}-0.ref.psd'):
            assert read(folder/path) == ref, (path,names,steps)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
