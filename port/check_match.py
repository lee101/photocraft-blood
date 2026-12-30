"""Grow and Similar: compare every output byte against pinned PhotoCraft."""
import json
from pathlib import Path
import tempfile

from PIL import Image
from psd_tools import PSDImage

from check_fill import run
from check_fx import oracle
from check_trace import box, soft


def color_layers(folder):
    palette = [(96, 130, 150, 255), (128, 120, 150, 255), (160, 120, 150, 255),
               (10, 250, 100, 255), (96, 130, 150, 224), (96, 130, 150, 128),
               (0, 0, 0, 0), (200, 130, 120, 0), (96, 130, 150, 0)]
    pixels = bytearray()
    bottom = bytearray()
    for y in range(256):
        for x in range(256):
            bottom.extend((x, y, 240))
            if y < 128:
                pixels.extend(palette[(x//16 + (y//16)*2) % len(palette)])
            else:
                pixels.extend((x, y, (x*97+y*17) % 256, 255))
    Image.frombytes('RGBA', (256, 256), bytes(pixels)).save(folder/'colors.png')
    Image.frombytes('RGB', (256, 256), bytes(bottom)).save(folder/'bottom.png')
    run(folder, [dict(op='load', path='bottom.png'), dict(op='add_layer', name='Top'),
                 dict(op='load', path='colors.png'), dict(op='save', path='input.psd')], 0)


def fixture(folder):
    color_layers(folder)
    seeds = [[box(4, 3, 1, 1)], [box(100, 5, 6, 7)], [box(73, 6, 4, 4)],
             [box(15, 3, 2, 1), box(53, 75, 20, 20, 1)],
             [box(74, 167, 80, 60, oval=True)], soft(3.25)]
    groups = []
    for seed, source in enumerate(seeds):
        steps = []
        variants = [[dict(op='select.'+op, tolerance=t, sampleAllLayers=all_layers)]
                    for op in ('grow', 'similar') for all_layers in (False, True)
                    for t in (0, 1, 30.9, 31, 32, 64, 127, 255)]
        variants.append([dict(op='select.grow'), dict(op='select.similar', tolerance=1)])
        for batch in [[]]+variants:
            name = str(len(groups)) if batch else f'seed{seed}'
            if batch:
                groups.append((seed, batch))
            steps += [dict(op='open', path='input.psd')]+source+batch+[
                dict(op='layer.layerMask.revealSelection'), dict(op='save', path=name+'.psd')]
        run(folder, steps, 0)
    (folder/'modify.json').write_text(json.dumps(groups))


def compare(folder, label='Grow/Similar'):
    groups = json.loads((folder/'modify.json').read_text())
    failed = []
    for i, (seed, ops) in enumerate(groups):
        doc = PSDImage.open(folder/f'{i}.psd')
        mask = doc[-1].mask
        plane = Image.new('L', doc.size, mask.background_color)
        plane.paste(mask.topil(), mask.bbox[:2])
        got = plane.tobytes()
        ref = (folder/f'{i}.gray').read_bytes()
        assert len(got) == len(ref) == 65536
        if got != ref:
            failed.append((i, seed, ops, sum(a != b for a, b in zip(got, ref))))
    assert not failed, failed
    print(f'PhotoCraft: {len(groups)} {label} masks byte-exact')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'modify', 'engine-core')
        compare(folder)
