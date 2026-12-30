"""Generated FILE-215 stress cases. Needs Pillow and psd-tools; run outside timed CI."""
import json
import os
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from PIL import Image
from psd_tools import PSDImage

exe = Path(__file__).resolve().parents[1] / ('openshopblood.exe' if os.name == 'nt' else 'openshopblood')


def run(work, label, script):
    (work / 'script.json').write_text(json.dumps(script))
    start = perf_counter()
    subprocess.run([exe, '--script', 'script.json'], cwd=work, check=True)
    print(f'{label}: {perf_counter()-start:.3f}s (wall time including process startup)')


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    w, h = 5000, 4000
    img = Image.new('RGBA', (w, h), (34, 56, 78, 255))
    for y in range(h):
        img.putpixel((y, y), (y % 256, 17, 255, 53))
    img.save(work / 'in.tif', compression='tiff_lzw', tiffinfo={317: 2})
    run(work, '20 MP LZW open + raw flat TIFF save', {'commands': [
        {'op': 'open', 'path': 'in.tif'}, {'op': 'save', 'path': 'out.tif'}]})
    with Image.open(work / 'out.tif') as out:
        assert out.mode == 'RGBA' and out.size == img.size
        for y in range(0, h, 100):
            box = (0, y, w, y+100)
            assert out.crop(box).tobytes() == img.crop(box).tobytes()
    del img
    commands = []
    for i in range(1, 150):
        commands.append({'op': 'add_layer', 'name': f'Ink {i}'})
        commands.append({'op': 'filled_rect', 'x0': i, 'x1': i+1, 'y0': 4, 'y1': 12, 'color': 0xff000000+i})
    commands.extend([{'op': 'save', 'path': 'stack.tiff', 'tiff_layers': True},
                     {'op': 'open', 'path': 'stack.tiff'}, {'op': 'save', 'path': 'stack.psd'}])
    run(work, '150 layers (160x64) create + TIFF save/open + PSD save',
        {'width': 160, 'height': 64, 'commands': commands})
    psd = PSDImage.open(work / 'stack.psd')
    assert len(psd) == 150
    for i in range(1, 150):
        assert psd[i].name == f'Ink {i}'
        assert psd[i].topil().getpixel((i, 6)) == (0, 0, i, 255)
    print('All 20 MP pixels and all 149 added layer names and paint samples OK')
