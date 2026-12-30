"""Compare SHC bytes and exchange user presets with the pinned session."""
import json
from pathlib import Path
import struct
import tempfile

from check_fill import run
from check_fx import oracle

prefix = 'layer.layerStyle.contours.'


def fixture(folder):
    label = '曲線'.encode('utf-16-be')
    data = struct.pack('>4sHIII', b'8BFS', 1, 1, 1, 2) + label + b'\0\0'
    data += struct.pack('>7HII', 3, 0, 0, 180, 100, 255, 255, 0, 255)
    (folder/'old.shc').write_bytes(data)
    curve = dict(points=[[1, 1], [0, 0], [.25, .75]], corners=[False, False, True])
    ops = [dict(op=prefix+'new', name='Cone', contour='Cone'),
           dict(op=prefix+'new', name=' Ångström ', contour=curve),
           dict(op=prefix+'new', name='Ångström', contour='Ring - Double'),
           dict(op=prefix+'new', contour='Linear'),
           dict(op=prefix+'delete', name='Contour 4'),
           dict(op=prefix+'load', path='old.shc')]
    run(folder, ops+[dict(op=prefix+'save', path='blood.shc')])
    ops += [dict(op=prefix+'save', path='photo.shc'),
            dict(op=prefix+'load', mode='replace', path='blood.shc'),
            dict(op=prefix+'load', path='old.shc'),
            dict(op=prefix+'save', names=['曲線 2', 'Ångström 2', 'Cone 2', 'Ångström'], path='reply.shc')]
    (folder/'library.json').write_text(json.dumps(ops))


def compare(folder):
    assert (folder/'photo.shc').read_bytes() == (folder/'blood.shc').read_bytes()
    ops = json.loads((folder/'library.json').read_text())[-3:]
    ops[0]['path'] = 'photo.shc'
    ops[-1]['path'] = 'out.shc'
    run(folder, ops)
    assert (folder/'out.shc').read_bytes() == (folder/'reply.shc').read_bytes()
    print('PhotoCraft: SHC v1 import, v2 byte equality, both directions and named subset passed')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'contour_lib', 'engine-core')
        compare(folder)
