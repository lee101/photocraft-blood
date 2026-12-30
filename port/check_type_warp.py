"""Warp editable text, exchange PSDs, then change the text in both engines."""
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from check_fx import oracle
from check_layer_warp import run


def fixture(folder):
    cases = []
    for font, text in [('Inter-Regular', 'BLOOD'), ('Inter-SemiBold', 'AVATAR'), ('JetBrainsMono-Regular', 'Café')]:
        run(folder, [dict(op='type.create', text=text, font=font, x=45, y=142,
                          size=42, color=0xff285890), dict(op='save', path=font+'.psd')])
        for i, style in enumerate(('arc arcLower arcUpper arch bulge shellLower shellUpper '
                                   'flag wave fish rise fisheye inflate squeeze twist').split()):
            cases.append([font, dict(op='type.warpText', style=style, bend=-42 if i%2 else 46,
                                     horizontalDistortion=13, verticalDistortion=-8,
                                     orientation='vertical' if i%3 == 1 else 'horizontal')])
    for cmd in [dict(op='type.warpText'), dict(op='type.warpText', style='none'),
                dict(op='type.warpText', bend=0), dict(op='type.warpText', bend=145),
                dict(op='edit.transform.warp', style='wave', bend=30, move=[4.0, -7]),
                dict(op='edit.transform.warp', style='arc', bend=0)]:
        cases.append(['Inter-Regular', cmd])
    (folder/'cases.json').write_text(json.dumps(cases))
    reports = []
    for i, (src, cmd) in enumerate(cases):
        out = run(folder, [dict(op='open', path=src+'.psd'), cmd,
                           dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd'),
                           dict(op='type.edit', text='BOOK'), dict(op='save', path=f'{i}.edit.png')])
        reply = next(x for x in out if 'warp' in x or 'changed' in x)
        reply.pop('layer', None)
        reports.append(reply)
    (folder/'reports.json').write_text(json.dumps(reports))


def compare(folder, label='Warp Text'):
    reports = json.loads((folder/'reports.json').read_text())
    exact = 0
    worst = 0
    for i, reply in enumerate(reports):
        ref = json.loads((folder/f'{i}.reply').read_text())
        assert ref == reply, (i, ref, reply)
        run(folder, [dict(op='open', path=f'{i}.ref.psd'), dict(op='type.edit', text='BOOK'),
                     dict(op='save', path=f'{i}.import.png')])
        def img(name):
            p = folder/f'{i}.{name}'
            if name.endswith('rgba'):
                return Image.frombytes('RGBA', (256, 256), p.read_bytes())
            return Image.frombytes('RGBA', (256, 256), Image.open(p).convert('RGBa').tobytes())
        for left, right in [('live.rgba', 'png'), ('edited.rgba', 'edit.png')]:
            a, b = img(left), img(right)
            assert a.getbbox() and b.getbbox(), (i, left)
            peak = max(hi for _, hi in ImageChops.difference(a, b).getextrema())
            assert peak <= 1, (i, left, peak)
            exact += peak == 0
            worst = max(worst, peak)
        assert img('edited.rgba').tobytes() == img('blood.rgba').tobytes(), i
        assert img('edit.png').tobytes() == img('import.png').tobytes(), i
    print(f'PhotoCraft: {len(reports)} {label} replies, {exact}/{len(reports)*2} '
          f'exact premultiplied RGBA renders (peak {worst}), '
          f'{len(reports)*2} exact PSD edit round trips')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_warp', 'engine-core')
        compare(folder)
