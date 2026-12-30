"""Check PhotoCraft's real quality conversion, craft-jpeg and pinned images. Requires Pillow."""
import json
import os
from pathlib import Path
import subprocess
import struct
import tempfile
from PIL import Image, ImageChops, ImageOps, ImageStat

root = Path(__file__).resolve().parents[1]
pc = root.parent / 'photocraft'
libs = root.parent / 'photocraft-deps/craft-libs'
for repo, expected in [(pc, '364af956a07dc1e55bced37308359ab933243d22'),
                       (libs, 'a7a019e1a4b923a2cd3d75f367214e3d56f92c6f')]:
    actual = subprocess.check_output(['git', '-C', repo, 'rev-parse', 'HEAD'], text=True).strip()
    if actual != expected:
        raise SystemExit(f'expected {expected} in {repo}')


def extract(path, name):
    text = subprocess.check_output(['git', '-C', pc, 'show', f'HEAD:{path}'], text=True)
    start = text.index(f'pub fn {name}(')
    end = text.index('\n}', start) + 2
    return text[start:end] + '\n'


exe = root / ('openshopblood.exe' if os.name == 'nt' else 'openshopblood')
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    path = json.dumps(str(libs / 'crates/jpeg'), ensure_ascii=False)
    (work / 'Cargo.toml').write_text(
        '[package]\nname="jpeg-oracle"\nversion="0.1.0"\nedition="2024"\n'
        f'[dependencies]\ncraft-jpeg={{path={path}}}\n'
    )
    (work / 'src').mkdir()
    (work / 'src/main.rs').write_text(
        extract('crates/engine-core/src/cmd/file_cmds/save.rs', 'jpeg_quality')
        + extract('crates/ui-egui/src/dialogs/jpeg_options_ui.rs', 'quality_from_percent')
        + (root / 'port/jpeg_oracle.rs').read_text()
    )
    subprocess.run(['cargo', 'run', '--quiet', '--', exe], cwd=work, check=True)

    data = libs / 'crates/jpeg/tests/data'
    ref12 = (data / 'testorig12.ppm').read_bytes()
    assert ref12.startswith(b'P6\n227 149\n4095\n')
    expected = bytes((sample * 255 + 2047) // 4095 for sample, in struct.iter_unpack('>H', ref12[16:]))
    subprocess.run([exe, 'convert', data / 'testorig12.jpg', '12.ppm'], cwd=work, check=True)
    encoded = (work / '12.ppm').read_bytes()
    assert encoded.startswith(b'P6\n227 149\n255\n')
    actual = encoded[15:]
    assert len(expected) == len(actual)
    errors = [abs(a-b) for a, b in zip(expected, actual)]
    print(f'12-bit JPEG vs libjpeg-turbo reference reduced to 8 bits: MAE {sum(errors)/len(errors):.4f}, max {max(errors)}')
    assert max(errors) <= 2 and sum(errors)/len(errors) < 0.1

    docs = sorted((pc / 'docs/images').rglob('*.jpg'))
    assert len(docs) == 10
    fixtures = sorted(data.glob('*huffman*.jpg')) + [data / 'testorig.jpg']
    assert len(fixtures) == 4
    for path in docs + fixtures:
        subprocess.run([exe, 'convert', path, 'image.ppm'], cwd=work, check=True)
        with Image.open(path) as src, Image.open(work / 'image.ppm') as result:
            ref = ImageOps.exif_transpose(src).convert('RGB')
            assert ref.size == result.size
            diff = ImageChops.difference(ref, result)
            assert max(ImageStat.Stat(diff).mean) < 0.2, path
            assert max(v for _, v in diff.getextrema()) <= 5, path
    print('10 PhotoCraft documentation images + 4 craft-jpeg 8-bit Huffman fixtures OK')
