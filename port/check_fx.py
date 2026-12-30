"""Exercise the pinned PhotoCraft application's PSD importer and exporter."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image
from psd_tools import PSDImage

root = Path(__file__).resolve().parents[1]
reference = root.parent / 'photocraft'
revision = '364af956a07dc1e55bced37308359ab933243d22'
binary = root / ('openshopblood.exe' if os.name == 'nt' else 'openshopblood')


def run(folder, commands):
    job = dict(width=64, height=48, commands=commands)
    (folder / 'fx.json').write_text(json.dumps(job))
    subprocess.run([binary, '--script', 'fx.json'], cwd=folder, check=True)


def fixture(folder):
    Image.new('RGB', (64, 48), '#224466').save(folder / 'source.png')
    ops = [dict(op='smart.place', path='source.png'),
           dict(op='select_rect', x0=5, y0=5, x1=50, y1=40)]
    for kind in [3, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17]:
        ops.append(dict(op='filter', value=kind, radius=3, amount=60))
    ops += [dict(op='layer.smartFilter.setParams', index=1, opacity=65, blend=2),
            dict(op='save', path='fx.psd')]
    run(folder, ops)


def returned(folder):
    run(folder, [dict(op='open', path='reply.psd'), dict(op='select_layer', value=1),
                 dict(op='layer.smartFilter.setParams', index=0, fx_radius=5),
                 dict(op='save', path='roundtrip.psd')])
    psd = PSDImage.open(folder / 'roundtrip.psd')
    smart = psd[1].smart_object
    assert smart.data == (folder / 'source.png').read_bytes()
    items = smart.low_level.data[b'filterFX'][b'filterFXList']
    assert len(items) == 13 and not items[0][b'enab'].value
    assert items[0][b'blendOptions'][b'Opct'].value == 40
    assert items[0][b'blendOptions'][b'Md  '].enum == b'multiply'
    assert items[0][b'Fltr'][b'Rds '].value == 5
    print('OpenShop re-edited PhotoCraft export; original bytes and upstream edits retained')


def oracle(folder, name, crate='io'):
    ref = folder / 'ref'
    subprocess.run(['git', 'clone', '--quiet', '--no-checkout', '--local', reference, ref], check=True)
    subprocess.run(['git', 'checkout', '--quiet', '--detach', revision], cwd=ref, check=True)
    examples = ref / 'crates' / crate / 'examples'
    examples.mkdir(exist_ok=True)
    shutil.copyfile(root / f'port/{name}_oracle.rs', examples / f'openshop_{name}.rs')
    subprocess.run(['cargo', 'run', '--locked', '-p', f'photocraft-{crate}', '--example', f'openshop_{name}',
                    '--', folder], cwd=ref, check=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'fx')
        returned(folder)
