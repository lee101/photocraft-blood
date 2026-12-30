"""Compare native mask samples and Mixer Brush effects on individual channels."""
from pathlib import Path
import tempfile

from psd_tools import PSDImage
import check_press_mask
import check_split
from check_fx import oracle
from check_inks import source


def targets():
    select = dict(op='select.rect', x=12, y=9, width=40, height=30, ellipse=True, antiAlias=True)
    q = dict(op='select.editInQuickMaskMode')
    save = dict(op='select.saveSelection')
    for name in ('rgb0', 'g1'):
        yield name, [select, q], 'quickMask', [q, save]
    for name in ('rgb0', 'm0_0'):
        before = [dict(op='layer.layerMask.revealAll')] if name == 'rgb0' else []
        yield name, before, 'mask', []
    for kind in ('selected', 'masked', 'spot'):
        create = (dict(op='channel.newSpot', fromSelection=True) if kind == 'spot'
                  else dict(op='channel.new', fill='selection', indicates=kind))
        yield 'rgb0', [select, create, dict(op='select.deselect')], dict(channel=0), []
    for i in (1, 4, 5):
        yield 'mixed', [dict(op='channel.target', channel=i)], dict(channel=i), []


def edges():
    for name, start, target, finish in targets():
        cmd = dict(op='paint.mixerBrush', points=[[1, 2], [33, 8], [50, 11]], size=13, seed=37, target=target)
        sample = dict(op='brush.mixer.sample', points=[[1.5, 2.5]], size=15, target=target)
        for steps in ([cmd], [dict(cmd,color='#297dc7')], [sample,cmd],
                      [dict(sample,sampleAllLayers=True),cmd], [dict(op='brush.mixer.load', color='#2266bd'),cmd],
                      [dict(op='brush.mixer.clean'),cmd]):
            yield [name], start+steps+finish, 1
        if name != 'mixed':
            unselected = dict(op='brush.mixer.sample', points=[[22.5, 17.5]], size=15)
            yield [name], start+[unselected,cmd]+finish, 1
            yield [name], start+[dict(op='paint.mixerLoad', x=15, y=18),cmd]+finish, 1


def cases():
    yield from edges()
    select = dict(op='select.rect', x=15, y=8, width=36, height=25, ellipse=True, antiAlias=True)
    dot = dict(op='paint.mixerBrush', points=[[27.5, 24.5]], size=13, seed=37)
    drag = dict(dot, points=[[17, 16, .4], [27, 30, .82], [55, 17, .67]], hardness=.41, flow=47)
    grid = dict(op='brush.mixer.sample', points=[[22.5, 17.5]], size=15)
    for name, start, target, finish in targets():
        for c in (dot, drag):
            for color in ('#000000', '#ffffff', '#2369c7'):
                for wet, mix in ((0, 0), (45, 73)):
                    op = dict(c, target=target, color=color, wet=wet, mix=mix)
                    yield [name], start+[op]+finish, 1
            cmd = dict(c, target=target, color='#c74188')
            yield [name], start+[select, cmd]+finish, 1
            yield [name], start+[dict(cmd, sampleAllLayers=True)]+finish, 1
            yield [name], start+[dict(grid, target=target), dict(c, target=target)]+finish, 1
            if target != 'mask':
                yield [name], start+[c]+finish, 1


def inputs(folder):
    (folder/'mixed.psd').write_bytes(source('mixed', 0))
    check_press_mask.inputs(folder)


def fixture(folder):
    inputs(folder)
    check_split.fixture(folder, cases)


def masks(path):
    doc = PSDImage.open(path)
    result = []
    for layer in doc:
        if not layer.has_mask():
            continue
        m = layer.mask
        # PSD writers may crop the mask differently; include pixels outside the canvas.
        samples = {}
        if m.width and m.height:
            for i, value in enumerate(m.topil().tobytes()):
                if value != m.background_color:
                    samples[m.left+i%m.width, m.top+i//m.width] = value
        result.append((m.background_color, samples))
    return result


def compare(folder):
    check_split.compare(folder, cases)
    jobs = list(cases())
    for i, (_, steps, _) in enumerate(jobs):
        if not any(op.get('target') == 'mask' for op in steps):
            continue
        ref = masks(folder/f'{i}-0.ref.psd')
        assert ref
        for path in (f'{i}-0.psd', f'{i}-0.import.psd', f'{len(jobs)+i}-0.ref.psd'):
            assert masks(folder/path) == ref, path


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root, 'split', 'engine-paint')
        compare(root)
