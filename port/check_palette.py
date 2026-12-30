"""Bitmap/Indexed PSD and Type tool commits through PhotoCraft engine-vector."""
import json
from pathlib import Path
from struct import pack
import tempfile
import zlib

from PIL import Image

from check_fx import oracle
from check_layer_warp import run


COLORS = [(255, 255, 255), (0, 0, 0), (230, 40, 36), (0, 0, 255), (255, 255, 255),
          (40, 150, 180), (255, 0, 0), (0, 225, 35)]


def source(w, h, mode, method):
    bitmap = mode == 'bits'
    table = b''
    resources = b''
    if not bitmap:
        table = b''.join(bytes(ch).ljust(256, b'\0') for ch in zip(*COLORS))
        resources = pack('>4sHHIH', b'8BIM', 1046, 0, 2, len(COLORS))
        if mode == 'alpha':
            resources += pack('>4sHHIH', b'8BIM', 1047, 0, 2, 6)
    rows = []
    for y in range(h):
        if bitmap:
            row = bytearray((w+7)//8)
            for x in range(w):
                if (x//13 + y//9) % 4 == 0:
                    row[x//8] |= 128 >> (x % 8)
            rows.append(bytes(row))
        else:
            rows.append(bytes((x//13 + y//9) % len(COLORS) for x in range(w)))
    raw = b''.join(rows)
    if method == 1:
        encoded = [b''.join(bytes([len(row[k:k+128])-1]) + row[k:k+128]
                            for k in range(0, len(row), 128)) for row in rows]
        body = b''.join(pack('>H', len(row)) for row in encoded) + b''.join(encoded)
    elif method == 3:
        body = zlib.compress(b''.join(row[:1]+bytes((b-a) % 256 for a, b in zip(row, row[1:])) for row in rows))
    else:
        body = zlib.compress(raw) if method == 2 else raw
    header = pack('>4sH6xHIIHHI', b'8BPS', 1, 1, h, w, 1 if bitmap else 8,
                  0 if bitmap else 2, len(table))
    return header + table + pack('>I', len(resources)) + resources + pack('>IH', 0, method) + body, raw


def cases():
    for mode in ('bits', 'indexed', 'alpha'):
        for method in range(3 if mode == 'bits' else 4):
            for width in (1, 7, 8, 9, 127, 128, 173):
                yield mode, method, width, None, None
        for color in ('#000000', '#ffffff', '#ff0000', '#00ff00', '#0000ff', '#92159900', '#31a3ba'):
            for clip in (None, dict(x=36, y=20, width=42, height=50)):
                yield mode, 1, 173, clip, dict(text='B8O', font='Inter-Regular', size=54,
                                              x=13, y=72, color=color)
        for font in ('Inter-SemiBold', 'JetBrainsMono-Regular'):
            for x in (-33, 92):
                yield mode, 0, 173, None, dict(text='Café', size=44, x=x, y=40, color='#de2913',
                                               font=font, underline=True, antialias='strong')


def fixture(folder):
    jobs = []
    for i, (mode, method, w, clip, text) in enumerate(cases()):
        name = f'{mode}-{method}-{w}'
        jobs.append([name, clip, text])
        data, raw = source(w, 101, mode, method)
        (folder/f'{name}.psd').write_bytes(data)
        steps = [dict(op='open', path=name+'.psd')]
        if clip:
            steps.append(dict(op='select.rect', **clip))
        if text:
            steps.append(dict(op='type.commit', **text))
        steps.extend([dict(op='save', path=f'{i}.psd'), dict(op='save', path=f'{i}.png')])
        if text:
            # Transport the binary selection in the alpha channel of a separate PNG.
            steps.extend([dict(op='set_opacity', value=0), dict(op='add_layer', name='selection'),
                          dict(op='filled_rect', x0=0, y0=0, x1=w-1, y1=100, color=0xffffffff),
                          dict(op='save', path=f'{i}.mask.png')])
        replies = run(folder, steps)
        (folder/f'{i}.json').write_text(json.dumps(replies))
        result = (folder/f'{i}.psd').read_bytes()
        assert result[:26] == data[:26], i
        if not text:
            assert result.endswith(raw), (i, 'changed index/bit plane')
    (folder/'cases.json').write_text(json.dumps(jobs))


def pixels(path):
    return Image.open(path).convert('RGBa').tobytes()


def compare(folder):
    count = 0
    for i, (_, _, _, _, text) in enumerate(cases()):
        if text:
            count += 1
            reply = json.loads((folder/f'{i}.reply').read_text())
            assert [reply] == json.loads((folder/f'{i}.json').read_text()), (i, reply)
            assert Image.open(folder/f'{i}.mask.png').convert('RGBA').getchannel('A').tobytes() == (folder/f'{i}.gray').read_bytes(), (i, 'selection')
        expected = (folder/f'{i}.rgba').read_bytes()
        assert pixels(folder/f'{i}.png') == expected, (i, 'live')
        assert (folder/f'{i}.blood.rgba').read_bytes() == expected, (i, 'PhotoCraft reopen')
        run(folder, [dict(op='open', path=f'{i}.ref.psd'),dict(op='save', path=f'{i}.import.png')])
        assert pixels(folder/f'{i}.import.png') == expected, (i, 'Blood reopen')
    print(f'PhotoCraft: {i+1} Bitmap/Indexed PSD workflows exact in both directions; {count} painted selections')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'palette', 'engine-vector')
        compare(folder)
