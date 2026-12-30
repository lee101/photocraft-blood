"""Round-trip ink densities separately from the print preview."""
import json
from pathlib import Path
from struct import pack
import tempfile
import zlib

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import oracle
from check_layer_warp import run


def resource(key, body):
    return pack('>4sHHI', b'8BIM', key, 0, len(body)) + body + bytes(len(body)%2)


def source(mode, method):
    w, h = 173, 101
    n = dict(rgb=3, mono=1, mixed=6, plain=2, spot=4, trio=3, interleaved=5, pair=3)[mode]
    header = pack('>4sH6xHIIHHI', b'8BPS', 1, n, h, w, 8, 3 if mode == 'rgb' else 7, 0)
    resources = b''
    if mode not in ('plain', 'rgb'):
        names = info = b''
        for j in range(n):
            name = f'Tönt {j}\0'.encode('utf-16be')
            names += pack('>I', len(name)//2) + name
            kind = j-4 if mode == 'mixed' and j >= 4 else 2
            if mode in ('interleaved','pair') and j in (1,3):
                kind = j//2
            info += pack('>6HB', 0, j*12345, 65535-j*7000, j*6000, 0, j%3*50, kind)
        resources = resource(1045, names) + resource(1077, pack('>I', 1)+info)
    rows = [bytes((x*7+y*13+j*31)%256 for x in range(w)) for j in range(n) for y in range(h)]
    if method == 1:
        encoded = [b'\x7f'+row[:128]+bytes([w-129])+row[128:] for row in rows]
        body = b''.join(pack('>H', len(r)) for r in encoded) + b''.join(encoded)
    else:
        if method == 3:
            rows = [r[:1]+bytes((b-a)%256 for a,b in zip(r,r[1:])) for r in rows]
        body = b''.join(rows)
        if method:
            body = zlib.compress(body)
    return header + pack('>I',len(resources)) + resources + pack('>IH',0,method) + body


def cases():
    text = dict(text='B8O', font='Inter-Regular', x=12, y=65, size=42)
    for mode in ('spot','mixed','mono','plain','rgb'):
        base = [dict(op='image.mode.multichannel')] if mode == 'rgb' else []
        for method in range(4):
            yield mode, method, base
        channels = dict(plain=[None], rgb=[None,2,'Magenta'], mono=[None,0,'Tönt 0'],
                        mixed=[None,2,'Tönt 1'], spot=[None,3,'Tönt 2'])
        for channel in channels[mode]:
            target = base + ([] if channel is None else [dict(op='channel.target', channel=channel)])
            yield mode, 0, target + [dict(op='type.commit', **text)]
            for operation in ('new','add','subtract','intersect'):
                yield mode, 0, target + [dict(op='select.rect',x=24,y=20,width=60,height=65),
                                         dict(op='type.createSelection',fillInks=True,operation=operation,**text)]
    rgb = [dict(op='image.mode.rgb')]
    separate = [dict(op='image.mode.multichannel')]
    for mode in ('mono','plain','spot','mixed','trio','interleaved','pair','rgb'):
        base = separate if mode == 'rgb' else []
        for method in range(4):
            yield mode, method, base + rgb
        yield mode, 0, base + [dict(op='channel.target',channel=0),dict(op='type.commit',**text)] + rgb
        yield mode, 0, base + rgb + separate
        yield mode, 0, base + rgb + separate + rgb


def fixture(folder):
    jobs = []
    written = set()
    for i, (mode, method, steps) in enumerate(cases()):
        name = f'{mode}-{method}'
        jobs.append([name, steps])
        path = folder/f'{name}.psd'
        if name not in written:
            path.write_bytes(source(mode, method))
            written.add(name)
        replies = run(folder, [dict(op='open',path=path.name), *steps,
                               dict(op='save',path=f'{i}.psd'),dict(op='save',path=f'{i}.png')])
        (folder/f'{i}.json').write_text(json.dumps(replies))
    (folder/'cases.json').write_text(json.dumps(jobs))


def compare(folder):
    peak = 0
    transparent = 0
    for i, (_, _, steps) in enumerate(cases()):
        assert json.loads((folder/f'{i}.reply').read_text()) == json.loads((folder/f'{i}.json').read_text()), i
        assert (folder/f'{i}.planes').read_bytes() == (folder/f'{i}.blood.planes').read_bytes(), i
        run(folder, [dict(op='open', path=f'{i}.ref.psd'),dict(op='save', path=f'{i}.import.png'),
                     dict(op='save', path=f'{i}.import.psd')])
        if steps and steps[-1]['op'] == 'image.mode.rgb':
            alpha = (folder/f'{i}.planes').read_bytes()
            if alpha:
                transparent += 1
                assert (folder/f'{i}.import.psd').read_bytes().endswith(alpha), (i, 'alpha')
                run(folder, [dict(op='open', path=f'{i}.half.ref.psd'),dict(op='save', path=f'{i}.half.png'),
                             dict(op='save', path=f'{i}.half.psd')])
                src = PSDImage.open(folder/f'{i}.half.ref.psd')
                out = PSDImage.open(folder/f'{i}.half.psd')
                assert out.channels == src.channels == 4 + len(alpha)//(173*101), i
                assert out.image_resources.get_data(1045) == src.image_resources.get_data(1045), i
                assert out.low_level.layer_and_mask_information.layer_info.layer_count == -1, i
                assert Image.open(folder/f'{i}.half.png').convert('RGBA').getchannel('A').getextrema() == (128,128), i
                assert (folder/f'{i}.half.psd').read_bytes().endswith(alpha), i
        expected = Image.frombytes('RGB', (173,101), (folder/f'{i}.rgb').read_bytes())
        for actual in [Image.open(folder/f'{i}.png').convert('RGB'),
                       Image.open(folder/f'{i}.import.png').convert('RGB'),
                       Image.frombytes('RGB', expected.size, (folder/f'{i}.blood.rgb').read_bytes())]:
            delta = max(v for _,v in ImageChops.difference(actual,expected).getextrema())
            assert delta <= (0 if steps and steps[-1]['op'] == 'image.mode.rgb' else 1), (i, delta)
            peak = max(peak, delta)
    print(f'PhotoCraft: {i+1} ink/RGB workflows; exact planes, peak RGB delta {peak}; {transparent} transparency exchanges')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'inks','engine-vector')
        compare(folder)
