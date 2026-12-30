"""Sequential pickup, finger paint and signed layer and mask samples."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_cmyk
import check_focus
import check_focus_targets
import check_magic_eraser
import check_sponge_targets
from check_fx import oracle


def tools():
    yield dict(op='paint.smudge')
    yield dict(op='paint.smudge',fingerPainting=True)


def cases():
    yield from check_focus.cases(tools)
    for name in ('opaque','strip','alpha','stack','g2','lab2','press2'):
        for brush in tools():
            drag = dict(brush,size=16,hardness=78,points=[[13,22],[56,13],[14,17],[23,21]])
            for strength in (1,45,100):
                for mode in ('normal','lighten','color'):
                    yield [name],[dict(drag,sampleAllLayers=True,strength=strength,mode=mode)],1
    for name in ('opaque','strip','alpha','stack','g2','lab2','press2'):
        for color in ('#00a000','#ea45cc91',[0.53,0.02,0.831,0.73]):
            set_pair = dict(op='tools.setColors',foreground=color,background='#ce7a25')
            cmd = dict(op='paint.smudge',size=17,points=[[12,21],[53,26]],fingerPainting=True)
            yield [name],[set_pair,cmd],1
            yield [name],[set_pair,dict(op='tools.swapColors'),dict(cmd,strength=100)],1
            yield [name],[set_pair,dict(op='tools.defaultColors'),cmd],1


def targets():
    yield from check_focus_targets.cases(tools)


def fixture(folder):
    check_magic_eraser.inputs(folder)
    check_cmyk.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


def mask_fixture(folder):
    check_sponge_targets.fixture(folder,targets)


def mask_compare(folder):
    check_sponge_targets.compare(folder,targets)


if __name__ == '__main__':
    for setup,check in ((fixture,compare),(mask_fixture,mask_compare)):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            setup(root)
            oracle(root,'split','engine-paint')
            check(root)
