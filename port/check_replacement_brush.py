"""Shared tip and signed-edge cases plus open endpoint and hard modulation."""
from pathlib import Path
import tempfile

import check_background_brush
import check_background_extent
import check_brush_extent
import check_magic_eraser
import check_split
from check_fx import oracle


def cases():
    for suite in (check_background_brush,check_background_extent):
        for inputs,(stroke,),count in suite.cases():
            cmd = dict(stroke,op='paint.colorReplacement',color='#b138c2')
            cmd.pop('mouseShiftClick',None)
            yield inputs,[cmd],count
            if suite == check_background_brush:
                yield inputs,[dict(cmd,antiAlias=False)],count
    for name in ('opaque','strip','alpha'):
        for end in (39.995,40,40.002,40.005,42):
            cmd = dict(op='paint.colorReplacement',size=20,spacing=.1,seed=13,
                       points=[[10,21],[20,21],[end,21]],color='#b138c2',tolerance=93)
            yield [name],[cmd],1


def fixture(folder):
    check_brush_extent.inputs(folder)
    check_magic_eraser.inputs(folder)
    check_split.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
