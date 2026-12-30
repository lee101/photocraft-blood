"""Check layer Fill against PhotoCraft's CPU compositor on the same PSD layers."""
from pathlib import Path
import json
import subprocess
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import binary, oracle


def run(folder, commands, background=0xffffffff):
    job = dict(width=256, height=256, commands=commands, background=background)
    (folder / 'job.json').write_text(json.dumps(job))
    subprocess.run([binary, '--script', 'job.json'], cwd=folder, check=True)


def fixture(folder):
    for name, plane in [('bottom', 0), ('top', 1)]:
        data = bytearray()
        for d in range(256):
            for s in range(256):
                data.extend(((d, 255-d, (d*31) % 256), (s, 255-s, (s*73) % 256))[plane])
        Image.frombytes('RGB', (256, 256), bytes(data)).save(folder / (name + '.png'))
    semi = Image.open(folder / 'top.png')
    semi.putalpha(Image.frombytes('L', semi.size, bytes((i * 47 + i // 256) % 256 for i in range(65536))))
    semi.save(folder / 'alpha.png')
    for case in ('opaque', 'shaped', 'unshaped'):
        commands = [dict(op='load', path='bottom.png'), dict(op='add_layer', name='Overlay'),
                    dict(op='load', path='top.png' if case == 'opaque' else 'alpha.png'),
                    dict(op='set_transparency_shapes', value=int(case != 'unshaped')),
                    dict(op='set_blend_mode', value=17), dict(op='set_fill_opacity', value=50),
                    dict(op='save', path=case + '.psd')]
        for mode in (8, 9, 10, 11, 12, 14, 15, 17):
            commands.append(dict(op='set_blend_mode', value=mode))
            for pct in (1, 50, 99):
                commands.extend([dict(op='set_fill_opacity', value=pct),
                                 dict(op='save', path=f'{case}-{mode}-{pct}.png')])
        run(folder, commands)
    layer = PSDImage.open(folder / 'opaque.psd')[1]
    assert layer.opacity == 255 and layer.fill_opacity == 128


def compare(folder):
    cases = sorted(folder.glob('*.rgb'))
    assert (folder / 'shaped-17-50.rgb').read_bytes() != (folder / 'unshaped-17-50.rgb').read_bytes()
    assert len(cases) == 72
    errors = []
    for ref in cases:
        expected = Image.frombytes('RGB', (256, 256), ref.read_bytes())
        actual = Image.open(ref.with_suffix('.png')).convert('RGB')
        delta = max(hi for _, hi in ImageChops.difference(expected, actual).getextrema())
        if delta > 1:
            errors.append((ref.name, delta))
    assert not errors, errors
    print('PhotoCraft: 8 special modes x 3 Fill levels x 3 alpha cases x 65536 pixels within 1 channel level')
    run(folder, [dict(op='open', path='reply.psd'), dict(op='select_layer', value=1),
                 dict(op='set_opacity', value=60), dict(op='save', path='reply.tif', tiff_layers=True),
                 dict(op='open', path='reply.tif'), dict(op='save', path='check.psd')])
    top = PSDImage.open(folder / 'check.psd')[1]
    assert int(top.tagged_blocks.get_data(b"tsly")) == 0
    assert top.fill_opacity == 73 and top.opacity == 153
    print('PhotoCraft PSD -> OpenShop opacity edit -> layered TIFF -> PSD retained Fill byte 73')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'fill')
        compare(folder)
