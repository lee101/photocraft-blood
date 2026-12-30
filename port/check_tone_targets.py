"""Dodge and Burn on masks, spots, alpha, Quick Mask and signed layers."""
from pathlib import Path
import tempfile

import check_mixer_masks
import check_sponge_targets
from check_fx import oracle
from check_press_extent import FRAMES


def cases():
    for op in ('paint.dodge','paint.burn'):
        for name,start,target,finish in check_mixer_masks.targets():
            for band in ('midtones','shadows','highlights'):
                cmd = dict(op=op,range=band,flow=50,size=17,hardness=70,
                           points=[[1,2],[33,8],[50,11]],target=target)
                for c in (cmd,dict(cmd,protectTones=False),dict(cmd,exposure=100),
                          dict(cmd,opacity=65,exposure=23),dict(cmd,smoothing=False)):
                    yield [name],start+[c]+finish,1
        for mode in (3,4,1,9):
            for i,(x,y,w,h) in enumerate(FRAMES):
                for stack in range(1 if mode == 9 else 2):
                    dot = dict(op=op,size=19,hardness=60,seed=41,
                               points=[[x+w/2,y+h/2]],flow=50)
                    drag = dict(dot,points=[[-11,-5,.4],[19,19,.7],[63,36,.6],[80,54,.9]])
                    for c in (dot,drag,dict(drag,range='shadows'),dict(drag,protectTones=False)):
                        yield [f'b{mode}_{i}_{stack}'],[c],1


def fixture(folder):
    check_sponge_targets.fixture(folder,cases)


def compare(folder):
    check_sponge_targets.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
