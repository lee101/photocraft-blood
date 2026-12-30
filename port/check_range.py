"""Compare Select > Color Range to the pinned engine-core selection session."""
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image
from psd_tools import PSDImage

from check_fill import run
from check_fx import binary, oracle
from check_trace import box, soft


def cases(seed):
    for all_layers in (False, True):
        def cmd(**kw):
            return dict(op='select.colorRange', sampleAllLayers=all_layers, **kw)

        # Proof checks always read the composite, even when the flag is off.
        yield cmd(select='outOfGamut')
        yield cmd(select='outOfGamut', invert=True)
        if seed == 1:
            for mode in ('add', 'subtract', 'intersect'):
                yield cmd(select='outOfGamut', mode=mode)
        if seed == 0:
            for preset in ('reds', 'yellows', 'greens', 'cyans', 'blues', 'magentas',
                           'highlights', 'midtones', 'shadows', 'skinTones'):
                yield cmd(select=preset)
                yield cmd(select=preset, invert=True)
            for fuzz in (0, 35, 100):
                yield cmd(select='skinTones', fuzziness=fuzz)
                yield cmd(select='midtones', tonalRange=[40, 220], fuzziness=fuzz)
                yield cmd(select='highlights', tonalRange=156, fuzziness=fuzz)
                yield cmd(select='shadows', tonalRange=75, fuzziness=fuzz)
            for fuzz in (0, 1, 12, 40, 100, 200):
                yield cmd(points=[[73.5, 12.4]], fuzziness=fuzz)
                yield cmd(colors=['#428def', '#e9a475'], fuzziness=fuzz)
                yield cmd(points=[[170, 45], [68, 88]], subtractPoints=[[165, 88]], fuzziness=fuzz)
                yield cmd(points=[[170, 45], [68, 88]], subtractPoints=[[165, 88]],
                          order=['+', '-', '+'], fuzziness=fuzz, invert=True)
            for radius in (0, 20, 50, 100):
                yield cmd(points=[[161, 44], [81, 90]], localized=True, range=radius)
            yield cmd(color=[0.51, 0.6, 0.73])
            yield cmd(color='#8f5421')
        elif seed == 1:
            for mode in ('replace', 'add', 'subtract', 'intersect'):
                yield cmd(select='midtones', mode=mode)
                yield cmd(points=[[0, 0], [235, 90]], mode=mode, fuzziness=90, invert=True)
                yield cmd(points=[[133, 178]], mode=mode, localized=True, range=45)
        else:
            yield cmd(select='shadows')
            yield cmd(select='skinTones')
            yield cmd(select='blues', mode='add')
            yield cmd(points=[[13, 6]], fuzziness=0)
            yield cmd(points=[[5, 72], [123, 180]], localized=True, range=8)
            yield cmd(color='#e94916', fuzziness=100)
            yield cmd(invert=True)


def fixture(folder):
    pixels = bytearray()
    for y in range(256):
        for x in range(256):
            alpha = (255, 255, 127, 0)[y//64]
            pixels.extend((x, (x*7+y*5) % 256, (y*53+x) % 256, alpha))
    Image.frombytes('RGBA', (256, 256), bytes(pixels)).save(folder/'colors.png')
    Image.new('RGB', (256, 256), '#64a943').save(folder/'bottom.png')
    run(folder, [dict(op='load', path='bottom.png'), dict(op='add_layer', name='Top'),
                 dict(op='load', path='colors.png'), dict(op='save', path='input.psd')], 0)
    groups = []
    for seed, source in enumerate([[box(0, 0, 256, 256)], soft(3.25), []]):
        steps = []
        for cmd in [None]+list(cases(seed)):
            name = str(len(groups)) if cmd else f'seed{seed}'
            batch = [cmd] if cmd else []
            if batch:
                groups.append((seed, batch))
            steps += [dict(op='open', path='input.psd')]+source+batch
            if source or batch:
                steps.append(dict(op='layer.layerMask.revealSelection'))
            steps.append(dict(op='save', path=name+'.psd'))
            if len(steps) >= 120:
                run(folder, steps, 0)
                steps = []
        if steps:
            run(folder, steps, 0)
    for threshold in (1, 4, 7.5, 12, 20, 40):
        i = len(groups)
        batch = [dict(op='view.gamutWarning', threshold=threshold, on=threshold != 12),
                 dict(op='select.colorRange', select='outOfGamut')]
        groups.append((2, batch))
        commands = [dict(op='open', path='input.psd')]+batch+[
            dict(op='layer.layerMask.revealSelection'), dict(op='save', path=f'{i}.psd')]
        (folder/'proof.json').write_text(json.dumps(dict(width=256, height=256, commands=commands)))
        result = subprocess.run([binary, '--script', 'proof.json'], cwd=folder,
                                check=True, capture_output=True, text=True)
        (folder/f'{i}.actual').write_text(result.stdout.splitlines()[0])
    (folder/'modify.json').write_text(json.dumps(groups))


def compare(folder):
    groups = json.loads((folder/'modify.json').read_text())
    failed = []
    for i, (seed, ops) in enumerate(groups):
        if ops[0]['op'] == 'view.gamutWarning':
            actual = json.loads((folder/f'{i}.actual').read_text())
            expected = json.loads((folder/f'{i}.report').read_text())
            assert actual == expected, (actual, expected)
        got = PSDImage.open(folder/f'{i}.psd')[-1].mask.topil().tobytes()
        ref = (folder/f'{i}.gray').read_bytes()
        assert len(got) == len(ref) == 65536
        if got != ref:
            diffs = [abs(a-b) for a, b in zip(got, ref) if a != b]
            failed.append((i, len(diffs), max(diffs)))
    assert not failed, failed
    print(f'PhotoCraft: {len(groups)} Color Range masks byte-exact')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'modify', 'engine-core')
        compare(folder)
