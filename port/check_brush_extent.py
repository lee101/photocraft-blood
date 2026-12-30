"""Brush/eraser clipping to canvas union covered layer bounds."""
from pathlib import Path
import tempfile

import check_split
from check_fx import oracle
from check_rgb_sampled import bitmap
from check_press_extent import FRAMES, records
from check_press_layers import psd


def cases():
    drag = dict(op='paint.stroke', points=[[-8,-6],[10,18],[72,49],[84,58]],
                size=17, hardness=.4, seed=17, color='#2369c7')
    dual = dict(enabled=True,size=12,hardness=.51,spacing=.57,roundness=.45,angle=33,
                scatter=.68,bothAxes=True,count=2,mode='multiply',tip=bitmap(6,9,False,True))
    select = dict(op='select.rect', x=2, y=4, width=38, height=31)
    for colors in (4, 3):
        for i, (x,y,w,h) in enumerate(FRAMES):
            for stack in range(2):
                dot = dict(drag, points=[[x+w/2,y+h/2]])
                for steps in ([], [drag], [dot], [dict(drag, erase=True)],
                              [dict(dot, erase=True)], [select, drag],
                              [dict(drag, target=dict(color=1))],
                              [dict(drag, target=dict(colors=[0,2]))],
                              [dict(drag, opacity=.56, flow=.37)],
                              [drag, dict(dot, erase=True)], [dot, drag],
                              [dict(drag, brush=dict(wetEdges=True))], [dict(drag, brush=dict(dualBrush=dual))],
                              [dict(drag, brush=dict(tip=bitmap(24,32,True)))],
                              [dict(drag, erase=True, target=dict(color=1))],
                              [dict(drag, mode='multiply')] if colors == 3 else [dict(dot, target=dict(color=3))],
                              [dict(drag, mode='dissolve')] if colors == 3 else [dict(dot, brush=dict(dualBrush=dual))]):
                    yield [f'b{colors}_{i}_{stack}'], steps, 1


def inputs(folder):
    (folder/'render-layers').touch()
    for colors in (4, 3):
        for i, frame in enumerate(FRAMES):
            for stack in range(2):
                specs = [(b'norm',255,False,True)]*stack + [(b'norm',255,True,True)]
                (folder/f'b{colors}_{i}_{stack}.psd').write_bytes(
                    psd(specs, colors=colors, frames={stack:frame}))


def fixture(folder):
    inputs(folder)
    check_split.fixture(folder, cases)


def compare(folder, workflows=cases):
    check_split.compare(folder, workflows)
    jobs = list(workflows())
    for i, (sources, steps, _) in enumerate(jobs):
        ref = records(folder/f'{i}-0.ref.psd')
        for name in (f'{i}-0.psd', f'{i}-0.import.psd', f'{len(jobs)+i}-0.ref.psd'):
            assert records(folder/name) == ref, (name, sources, steps)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root, 'split', 'engine-paint')
        compare(root)
