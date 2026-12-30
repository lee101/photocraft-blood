"""Check block erasing and painting of layer masks, Quick Mask and channels."""
from pathlib import Path
import tempfile

import check_mixer_masks
import check_split
from check_fx import oracle


def cases():
    for name,start,target,finish in check_mixer_masks.targets():
        if target == 'quickMask':
            start[0] = dict(start[0],width=134,height=76)
        for zoom in (1/3,1,3,16,32):
            drag = dict(op='paint.pencil',block=True,zoom=zoom,seed=37,target=target,
                        points=[[1.2,1.4],[33,8],[51.2,27]])
            for cmd in (dict(drag,erase=True),dict(drag,color='#000000'),dict(drag,color='#2369c7')):
                yield [name],start+[cmd]+finish,1


def fixture(folder):
    check_mixer_masks.inputs(folder)
    check_split.fixture(folder,cases)


def compare(folder):
    check_split.compare(folder,cases)
    jobs = list(cases())
    for i, (_, steps, _) in enumerate(jobs):
        if not any(op.get('target') == 'mask' for op in steps):
            continue
        ref = check_mixer_masks.masks(folder/f'{i}-0.ref.psd')
        assert ref
        for path in (f'{i}-0.psd', f'{i}-0.import.psd', f'{len(jobs)+i}-0.ref.psd'):
            assert check_mixer_masks.masks(folder/path) == ref, path


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
