"""Exercise all seven Type > Anti-Alias methods in editable TySh layers."""
import json
from pathlib import Path
import tempfile

from psd_tools import PSDImage

from check_fx import oracle
from check_layer_warp import run
from check_type_warp import compare as compare_pixels

MODES = {
    'none': (b'Anno', 0),
    'sharp': (b'antiAliasSharp', 4),
    'crisp': (b'AnCr', 1),
    'strong': (b'AnSt', 2),
    'smooth': (b'AnSm', 3),
    'windows': (b'antiAliasPlatformGray', 3),
    'windowsLcd': (b'antiAliasPlatformLCD', 3),
}


def fixture(folder):
    cases = []
    reports = []
    for face, text in [('Inter-Regular', 'BLOOD'), ('Inter-SemiBold', 'AVATAR'),
                       ('JetBrainsMono-Regular', 'Café')]:
        for kind in ['flat', 'bend', 'italic', 'vertical', 'box']:
            src = face + '-' + kind
            create = dict(op='type.create', text=text, font=face, size=42,
                          x=37.25, y=143.5, color=0xff285890)
            if kind == 'italic':
                create['italic'] = True
            if kind == 'vertical':
                create.update(orientation='vertical', x=100.25, y=22.5, text=text[:5])
            if kind == 'box':
                create.update(text='gyp\nOverflow', box=[22, 30, 200, 33])
            bend = [dict(op='type.warpText', style='arc', bend=39)] if kind == 'bend' else []
            run(folder, [create, *bend, dict(op='save', path=src+'.psd')])
            commands = ['type.antiAlias.'+mode for mode in MODES]
            if kind in ['flat', 'vertical']:
                commands.append('type.orientation.'+('vertical' if kind == 'flat' else 'horizontal'))
            for op in commands:
                i = len(cases)
                cmd = dict(op=op)
                cases.append([src, cmd])
                out = run(folder, [dict(op='open', path=src+'.psd'), cmd,
                                   dict(op='save', path=f'{i}.png'), dict(op='save', path=f'{i}.psd'),
                                   dict(op='type.edit', text='BOOK'), dict(op='save', path=f'{i}.edit.png')])
                reports.append(next(x for x in out if 'antialias' in x or 'orientation' in x))
                if op.startswith('type.orientation.'):
                    continue
                mode = op.split('.')[-1]
                run(folder, [dict(create, antialias=mode), *bend, dict(op='save', path='direct.png'),
                             dict(op='type.antiAlias.'+('smooth' if mode == 'none' else 'none')),
                             dict(op='type.edit', text='BOOK', antialias=mode),
                             dict(op='save', path='edit.png')])
                assert (folder/'direct.png').read_bytes() == (folder/f'{i}.png').read_bytes()
                assert (folder/'edit.png').read_bytes() == (folder/f'{i}.edit.png').read_bytes()
    (folder/'cases.json').write_text(json.dumps(cases))
    (folder/'reports.json').write_text(json.dumps(reports))


def compare(folder):
    for i, (_, cmd) in enumerate(json.loads((folder/'cases.json').read_text())):
        mode = cmd['op'].split('.')[-1] if 'antiAlias' in cmd['op'] else 'smooth'
        for suffix in ('psd', 'ref.psd'):
            layer = PSDImage.open(folder/f'{i}.{suffix}')[-1]
            aa = layer._data.text_data[b'AntA'].enum
            assert (aa, layer.engine_dict['AntiAlias']) == MODES[mode], (i, suffix, aa)
    compare_pixels(folder, 'Anti-Alias and orientation')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'type_warp', 'engine-core')
        compare(folder)
