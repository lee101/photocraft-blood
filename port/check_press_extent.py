"""Compare signed CMYK layer rectangles, including every sample beyond the canvas."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage
import check_split
from check_fx import oracle
from check_press_layers import psd, W, H

FRAMES = [(-8, -6, W+16, H+12), (-20, 7, 37, 25), (11, -12, 50, 29),
          (42, 23, 47, 41), (W+3, -7, 14, 18), (-35, H+4, 26, 10)]


def inputs(folder, colors=4):
    for i, frame in enumerate(FRAMES):
        for stack in range(5):
            specs = [(b'norm', 255, stack != 3, True)]
            if stack in (1, 2, 4):
                specs = [(b'norm', 255, stack == 2, True),
                         (b'mul ' if stack == 2 else b'norm', 157, stack != 4, True)]
            frames = {len(specs)-1: frame}
            if stack == 2:
                frames[0] = FRAMES[0]
            (folder/f'edge{i}_{stack}.psd').write_bytes(psd(specs, colors=colors, frames=frames))


def cases(colors=4):
    hide = dict(op='layer.hideLayers')
    select = dict(op='select.rect', x=1, y=3, width=44, height=33, ellipse=True, antiAlias=True)
    drag = dict(op='paint.mixerBrush', points=[[2, 1], [28, 18], [71, 49]],
                size=17, seed=17, color='#c33679', hardness=.38)
    grid = dict(op='brush.mixer.sample', points=[[1.5, 2.5]], size=15)
    for i, (x, y, w, h) in enumerate(FRAMES):
        for stack in range(5):
            src = [f'edge{i}_{stack}']
            dot = dict(drag, points=[[x+w/2, y+h/2]])
            for steps in ([], [hide], [hide, dict(op='layer.showLayers')],
                          [dot], [drag], [select, drag], [dict(drag, target=dict(color=3 if colors == 4 else 1))],
                          [dict(drag, target=dict(colors=[1, 2]))], [grid, dict(dot, color='#000000')],
                          [drag, dict(dot, mix=85)], [dict(drag, sampleAllLayers=True)],
                          [dict(grid, sampleAllLayers=True), dict(dot, color='#000000')],
                          [dict(op='paint.stroke', points=[[20, 12], [35, 37]], size=9,
                                color='#387ac7', seed=17)]):
                yield src, steps, 1


def fixture(folder, colors=4):
    inputs(folder, colors)
    check_split.fixture(folder, lambda: cases(colors))


def records(path):
    layers = []
    for layer in PSDImage.open(path):
        planes = {}
        for c, data in zip(layer._record.channel_info, layer._channels, strict=True):
            planes[int(c.id)] = data.get_data(layer.width, layer.height, 8) if layer.width and layer.height else b''
        layers.append((layer.name, layer.visible, layer.opacity, layer.blend_mode, layer.bbox, planes))
    return layers


def compare(folder, colors=4):
    check_split.compare(folder, lambda: cases(colors))
    jobs = list(cases(colors))
    for i, (sources, steps, _) in enumerate(jobs):
        ref = records(folder/f'{i}-0.ref.psd')
        if not steps:
            source = records(folder/f'{sources[0]}.psd')
            # PhotoCraft materializes opaque alpha on displaced non-background rasters.
            if -1 not in source[-1][-1]:
                source[-1][-1][-1] = bytes([255])*len(source[-1][-1][0])
            assert source == ref, sources
        for name in (f'{i}-0.psd', f'{i}-0.import.psd', f'{len(jobs)+i}-0.ref.psd'):
            assert records(folder/name) == ref, (name, steps)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root, 'split', 'engine-paint')
        compare(root)
