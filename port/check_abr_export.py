"""Compare both round trips through pinned PhotoCraft, then replay their strokes."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

import check_abr
import check_abr_modern
import check_abr_texture
import check_rgb_fill
from check_abr_modern import cases, obj, section, word
from check_fx import binary, oracle


def sources(folder):
    for prefix, module in [('legacy', check_abr), ('modern', check_abr_modern), ('tile', check_abr_texture)]:
        module.sources(folder)
        for path in folder.glob('*.abr'):
            path.rename(folder / (prefix + '-' + path.stem + '.source'))
    axis = ('brVr', {'bVTy': 2, 'jitter': 26, 'Mnm ': 41})
    presets = [('brushPreset', {
        'Brsh': ('computedBrush', dict(Dmtr=12, Spcn=24)), 'useBrushSize': False,
        'protectTexture': True, 'usePaintDynamics': True, 'wtVr': axis, 'mxVr': axis,
        'toolOptions': ('PbTl', dict(opts, flow=62)),
    }) for opts in [dict(wetness=42, dryness=23, mix=71, sampleMerged=True),
                    dict(Wtns=14, load=33, mixRatio=81, useAllLayers=True),
                    {'wet': 32, 'Ld  ': 20, 'Mx  ': 18, 'Mrgd': True}]]
    desc = word(16) + obj('null', {'Brsh': presets})
    (folder / 'mixer.source').write_bytes(b'\x00\x06\x00\x02' + section(b'desc', desc))
    export(folder)


def export(folder):
    for path in sorted(folder.glob('*.source')):
        target = path.with_suffix('.abr')
        cmd = [binary, '--abr-export', path, target]
        subprocess.run(cmd, check=True, capture_output=True)
        original = target.read_bytes()
        checksum = path.with_suffix('.sha256')
        digest = sha256(original).hexdigest()
        if checksum.exists():
            assert checksum.read_text() == digest, target
        else:
            checksum.write_text(digest)
        assert original[:4] == b'\x00\x06\x00\x02'
        assert subprocess.run(cmd, capture_output=True).returncode != 0
        assert target.read_bytes() == original


def settings(folder):
    pairs = []
    for path in sorted(folder.glob('*.abr')):
        expected = json.loads(path.with_suffix('.expected').read_text())
        actual = json.loads(path.with_suffix('.actualref').read_text())
        assert expected == actual, path
        proc = subprocess.run([binary, '--abr', path], capture_output=True, check=True)
        presets = [json.loads(line) for line in proc.stdout.splitlines()]
        for p, q in zip(presets, expected, strict=True):
            for key in ('name', 'folder', 'captured'):
                assert p[key] == q[key], (path, key)
            pairs.append((p, q))
    assert len(pairs) == 169
    return pairs


def fixture(folder):
    pairs = settings(folder)
    check_rgb_fill.fixture(folder, lambda: cases(pairs, 0))
    path = folder / 'cases.json'
    jobs = json.loads(path.read_text())
    for i, (files, steps, _) in enumerate(cases(pairs, 1)):
        jobs[i] = [files, steps]
    path.write_text(json.dumps(jobs))


def compare(folder):
    pairs = settings(folder)
    check_rgb_fill.compare(folder, lambda: cases(pairs, 0))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        sources(folder)
        oracle(folder, 'abr_export', 'engine-paint')
        strokes = folder / 'strokes'
        strokes.mkdir()
        for path in folder.glob('*.*'):
            path.rename(strokes / path.name)
        fixture(strokes)
        oracle(strokes, 'split', 'engine-paint')
        compare(strokes)
