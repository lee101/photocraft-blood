"""Check source identity, projective sampling and PSD/TIFF interchange independently."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image
from psd_tools import PSDImage

root = Path(__file__).resolve().parents[1]
binary = root / ('openshopblood.exe' if os.name == 'nt' else 'openshopblood')


def run(work, commands, success=True):
    script = dict(width=240, height=140, commands=commands)
    (work / 'smart.json').write_text(json.dumps(script))
    result = subprocess.run([binary, '--script', 'smart.json'], cwd=work, capture_output=True)
    assert (result.returncode == 0) == success, result.stderr
    if not success:
        assert result.returncode == 1, result.returncode


def check_projection(layer, quad, pixels):
    # Independently solve the eight projective constraints in the destination->source direction.
    matrix, rhs = [], []
    for (x, y), (u, v) in zip(np.array(quad).reshape(4, 2), [(0, 0), (40, 0), (40, 25), (0, 25)]):
        matrix += [[x, y, 1, 0, 0, 0, -x*u, -y*u], [0, 0, 0, x, y, 1, -x*v, -y*v]]
        rhs += [u, v]
    h = np.append(np.linalg.solve(matrix, rhs), 1).reshape(3, 3)
    rgba = np.array(layer.topil().convert('RGBA'))
    count = 0
    for row in range(0, 140, 3):
        for col in range(0, 240, 3):
            u, v, w = h @ [col + .5, row + .5, 1]
            u, v = u/w, v/w
            if not (0 < u < 40 and 0 < v < 25):
                continue
            def taps(p, n):
                idx = np.arange(-1, 3) + int(np.floor(p-.5))
                r = abs(idx+.5-p)
                weights = np.where(r < 1, 1 + r*r*(1.25*r-2.25), -.75*(r-1)*(r-2)**2)
                return idx.clip(0, n-1), weights
            x, wx = taps(u, 40)
            y, wy = taps(v, 25)
            expected = np.einsum('ijk,i,j->k', pixels[np.ix_(y,x)], wy, wx)
            assert np.max(np.abs(rgba[row,col,:3] - expected.clip(0,255))) <= .501
            extent = np.abs((h[:2,:2]-np.outer([u,v], h[2,:2]))/w).sum(axis=1)
            share = np.minimum([min(u,40-u),min(v,25-v)]/extent+.5, 1)
            assert abs(rgba[row,col,3] - 255*share.prod()) <= .501
            count += 1
    assert count > 600
    return count


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    y, x = np.indices((25, 40))
    pixels = np.stack([x*6, y*10, (x+y)*4], axis=-1).astype('uint8')
    Image.fromarray(pixels).save(work / 'café.png')
    Image.new('RGB', (17, 30), '#14a490').save(work / 'new.jpg', quality=94)
    quad = [5, 18, 110, 5, 105, 105, 20, 123]
    run(work, [
        dict(op='smart.place', path='café.png', quad=quad),
        dict(op='smart.duplicate'),
        dict(op='smart.transform', quad=[130, 8, 200, 10, 215, 60, 140, 65]),
        dict(op='smart.newViaCopy'),
        dict(op='smart.transform', quad=[140, 75, 215, 75, 215, 125, 140, 125]),
        dict(op='save', path='embedded.psd'),
    ])
    doc = PSDImage.open(work / 'embedded.psd')
    a, b, c = [l.smart_object for l in list(doc)[1:]]
    assert a.kind == 'data' and a.filename == 'café.png'
    assert a.data == (work / 'café.png').read_bytes()
    assert a.unique_id == b.unique_id != c.unique_id
    assert list(a.transform_box) == quad
    count = check_projection(doc[1], quad, pixels)
    doc.save(work / 'external.psd')
    run(work, [
        dict(op='open', path='external.psd'), dict(op='select_layer', value=1),
        dict(op='smart.replace', path='new.jpg'),
        dict(op='save', path='layers.tif', tiff_layers=True, tiff_zip=True),
        dict(op='open', path='layers.tif'), dict(op='select_layer', value=2),
        dict(op='smart.export', path='copied.jpg'), dict(op='save', path='edited.psd'),
        dict(op='smart.rasterize'), dict(op='save', path='raster.psd'),
    ])
    edited = PSDImage.open(work / 'edited.psd')
    new = (work / 'new.jpg').read_bytes()
    assert (work / 'copied.jpg').read_bytes() == new
    assert edited[1].smart_object.data == edited[2].smart_object.data == new
    assert edited[3].smart_object.data == a.data
    assert edited[3].topil().tobytes() == doc[3].topil().tobytes()
    assert edited[1].topil().tobytes() != doc[1].topil().tobytes()
    raster = PSDImage.open(work / 'raster.psd')
    assert raster[2].kind == 'pixel' and raster.topil().tobytes() == edited.topil().tobytes()
    damaged = bytearray((work / 'embedded.psd').read_bytes())
    start = damaged.index(b'liFD')
    damaged[start-8:start] = b'\xff' * 8
    (work / 'bad.psd').write_bytes(damaged)
    run(work, [dict(op='open', path='bad.psd')], False)
    print(f'psd-tools: source bytes, instances, replace, TIFF, rasterize, damaged links, {count} projected pixels OK')
