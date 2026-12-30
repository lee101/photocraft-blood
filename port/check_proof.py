"""Compare Blood display previews and command replies with pinned PhotoCraft."""
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image

from check_fx import binary, oracle
from embed_proof import jobs, profiles, setup


def cases():
    yield from jobs()
    for profile in profiles:
        for enabled in (True, False):
            yield [setup(profile, 0), dict(op='view.proofColors', on=enabled),
                   dict(op='view.gamutWarning', threshold=4)]
    yield [dict(op='view.proofColors')]
    yield [dict(op='view.proofColors'), dict(op='view.proofColors')]
    yield [setup('working-cmyk', 0), dict(op='view.proofSetup.colorBlindnessDeuteranopia'),
           dict(op='view.gamutWarning', threshold=9.5)]
    yield [setup('srgb', 0), dict(op='view.proofSetup.workingMagentaPlate'),
           dict(op='view.gamutWarning', profile='sgray')]


def fixture(folder):
    data = bytearray()
    for y in range(64):
        for x in range(256):
            data.extend((x, (y*37+x*11) % 256, (y*3+x*19) % 256, (255, 128, 61, 255)[y % 4]))
    Image.frombytes('RGBA', (256, 64), bytes(data)).save(folder/'source.png')
    all_cases = list(cases())
    (folder/'proof.json').write_text(json.dumps(all_cases))
    for i, commands in enumerate(all_cases):
        steps = [dict(op='load', path='source.png')]+commands+[
            dict(op='view.savePreview', path=f'{i}.png'), dict(op='save', path='normal.png')]
        (folder/'job.json').write_text(json.dumps(dict(width=256, height=64, background=0, commands=steps)))
        result = subprocess.run([binary, '--script', 'job.json'], cwd=folder,
                                capture_output=True, text=True)
        assert not result.returncode, (i, commands, result.stderr)
        reports = [json.loads(s) for s in result.stdout.splitlines() if s.startswith('{')]
        (folder/f'{i}.actual').write_text(json.dumps(reports))
        assert Image.open(folder/'normal.png').convert('RGBA').tobytes() == data, i


def compare(folder):
    failed = []
    for i, _ in enumerate(cases()):
        actual = json.loads((folder/f'{i}.actual').read_text())
        expected = json.loads((folder/f'{i}.report').read_text())
        if actual != expected:
            failed.append((i, actual, expected))
        got = Image.open(folder/f'{i}.png').convert('RGBA').tobytes()
        ref = (folder/f'{i}.rgba').read_bytes()
        assert len(got) == len(ref) == 256*64*4
        if got != ref:
            diff = [abs(a-b) for a, b in zip(got, ref) if a != b]
            failed.append((i, len(diff), max(diff)))
    assert not failed, failed
    print(f'PhotoCraft: {i+1} previews byte-exact; all replies exact, normal exports unchanged')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, 'proof', 'engine-core')
        compare(folder)
