"""Check signed CMYK rasters after editing and exchanging layered TIFF and BigTIFF."""
import json
from pathlib import Path
import tempfile

from check_fx import oracle
from check_layer_warp import run
from check_press_extent import FRAMES, inputs, records
from check_press_layers import layers
from check_tiff_press import reduced


def fixture(folder):
    inputs(folder)
    jobs = []
    stroke = dict(op='paint.mixerBrush', points=[[1, 1], [38, 26], [71, 50]],
                  size=17, seed=23, mix=78, color='#c33679')
    for i in range(len(FRAMES)):
        for stack in range(5):
            for big in (False, True):
                for steps in ([], [stroke]):
                    name = f'edge{i}_{stack}.psd'
                    j = len(jobs)
                    alpha = (stack+i+int(big)) % 2 == 0
                    jobs.append((name, steps, True, big, alpha))
                    run(folder, [dict(op='open', path=name), *steps,
                                 dict(op='save', path=f'{j}.blood.tif', tiff_layers=True,
                                      tiff_bigtiff=big, tiff_transparency=alpha, tiff_pyramid=True,
                                      tiff_compression=('none', 'zip', 'lzw', 'packbits')[(i+j) % 4])])
    (folder/'press.json').write_text(json.dumps(jobs))


def compare(folder):
    jobs = json.loads((folder/'press.json').read_text())
    for i, job in enumerate(jobs):
        for part in ('raw', 'half'):
            assert (folder/f'{i}.ref.{part}').read_bytes() == (folder/f'{i}.blood.{part}').read_bytes(), (job, part)
        ref = records(folder/f'{i}.ref.psd')
        for tag in ('blood', 'ref'):
            name = f'{i}.{tag}.tif'
            run(folder, [dict(op='open', path=name), dict(op='save', path='back.psd'),
                         dict(op='open', path=name, tiff_page=1), dict(op='save', path='level.psd')])
            reduced(folder/'level.psd', (folder/f'{i}.ref.half').read_bytes())
            back = folder/f'{i}.{tag}.back.psd'
            if tag == 'ref' and job[0].endswith('_3.psd'):
                # PhotoCraft flattens a single implicit Background even with layers enabled.
                assert b'Adobe Photoshop Document Data Block' not in (folder/name).read_bytes()
                assert layers(folder/'back.psd') == layers(back), (job, name, 'flat input')
            else:
                assert records(folder/'back.psd') == ref, (job, name, 'Blood reopen')
                assert records(back) == ref, (job, name, 'PhotoCraft reopen')
    print(f'{len(jobs)} signed CMYK TIFF workflows; both levels and all layer samples exact')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root, 'tiff_press', 'engine-paint')
        compare(root)
