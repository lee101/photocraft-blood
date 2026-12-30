"""Focus tools: extra channels, mask data and layers crossing canvas edges."""
from pathlib import Path
import tempfile

import check_mixer_masks
import check_sponge_targets
from check_focus import tools
from check_fx import oracle
from check_press_extent import FRAMES


def cases(brushes=tools):
    for brush in brushes():
        for name,start,target,finish in check_mixer_masks.targets():
            cmd = dict(brush,flow=50,size=17,hardness=70,
                       points=[[1,2],[33,8],[50,11]],target=target)
            for c in (cmd,dict(cmd,mode='darken'),dict(cmd,strength=100),
                      dict(cmd,opacity=65,strength=23),dict(cmd,smoothing=False,mode='color')):
                yield [name],start+[c]+finish,1
        for mode in (3,4,1,9):
            for i,(x,y,w,h) in enumerate(FRAMES):
                for stack in range(1 if mode == 9 else 2):
                    dot = dict(brush,size=19,hardness=60,seed=41,
                               points=[[x+w/2,y+h/2]],flow=50)
                    drag = dict(dot,points=[[-11,-5,.4],[19,19,.7],[63,36,.6],[80,54,.9]])
                    for c in (dot,drag,dict(drag,mode='luminosity'),dict(drag,sampleAllLayers=True)):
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
