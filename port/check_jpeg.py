"""Native JPEG cross-reader test. Requires Pillow with libjpeg."""
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
from io import BytesIO

from PIL import Image, ImageChops, ImageOps, ImageStat, JpegImagePlugin

exe = Path(__file__).resolve().parents[1] / ('openshopblood.exe' if os.name == 'nt' else 'openshopblood')


def convert(folder, src, dest, fail=False, **kwargs):
    steps = [{'op': 'open', 'path': src}, {'op': 'save', 'path': dest, **kwargs}]
    (folder / 'test.json').write_text(json.dumps({'commands': steps}))
    result = subprocess.run([exe, '--script', 'test.json'], cwd=folder, capture_output=True)
    if fail:
        assert result.returncode == 1 and not (folder / dest).exists(), (kwargs, result)
    else:
        result.check_returncode()


def read_test(folder):
    convert(folder, 'in.jpg', 'out.png')
    with Image.open(folder / 'in.jpg') as reference, Image.open(folder / 'out.png') as actual:
        expected = ImageOps.exif_transpose(reference).convert('RGB')
        assert expected.size == actual.size
        diff = ImageChops.difference(actual.convert('RGB'), expected)
        assert max(ImageStat.Stat(diff).mean) < 0.5
        assert max(mx for _, mx in diff.getextrema()) <= 5


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    size = (93, 51)
    im = Image.frombytes('RGB', size, random.Random(13).randbytes(93*51*3))
    im.save(work / 'in.png')
    for mode in ['RGB', 'L', 'CMYK']:
        for progressive in [False, True]:
            for sub in ([0, 1, 2] if mode == 'RGB' else [0]):
                im.convert(mode).save(work / 'in.jpg', quality=95, progressive=progressive,
                                      subsampling=sub, restart_marker_blocks=5)
                assert b'\xff\xdd' in (work / 'in.jpg').read_bytes()
                read_test(work)
        print(mode, 'baseline/progressive with restarts OK')
    for orientation in range(1, 9):
        exif = Image.Exif()
        exif[274] = orientation
        im.save(work / 'in.jpg', quality=87, exif=exif)
        read_test(work)
    convert(work, 'in.jpg', 'kept.jpeg')
    with Image.open(work / 'kept.jpeg') as kept, Image.open(work / 'in.jpg') as source:
        assert kept.quantization == source.quantization
    print('All EXIF orientations and inferred source quality OK')

    for level in range(13):
        ref = BytesIO()
        im.save(ref, 'JPEG', quality=1+(99*level+6)//12)
        reference = Image.open(ref)
        variants = []
        for fmt in ['baseline', 'optimized', 'progressive']:
            convert(work, 'in.png', 'result.JPEG', quality=level, jpegFormat=fmt)
            with Image.open(work / 'result.JPEG') as encoded:
                assert bool(encoded.info.get('progressive')) == (fmt == 'progressive')
                assert encoded.size == size and JpegImagePlugin.get_sampling(encoded) == 2
                assert encoded.quantization == reference.quantization
                variants.append(encoded.tobytes())
        assert len(set(variants)) == 1
    print('13 levels x 3 formats: frame type, 4:2:0 sampling, quantization and pixels OK')
    for settings in [{'quality': -1}, {'quality': 13}, {'jpegFormat': 'other'}]:
        convert(work, 'in.png', 'invalid.jpg', fail=True, **settings)
    (work / 'bad.jpg').write_bytes((work / 'in.jpg').read_bytes()[:-8])
    convert(work, 'bad.jpg', 'invalid.png', fail=True)
    print('Invalid settings and truncated stream rejected')

    # PhotoCraft apps/photocraft-cli/tests/it/cli.rs: jpeg_format_chooses_the_scans
    for method in [None, 'baseline', 'optimized', 'progressive']:
        args = [] if method is None else ['--jpeg-format', method]
        subprocess.run([exe, 'convert', 'in.png', 'cli.jpg', '--quality', '87', *args], cwd=work, check=True)
        with Image.open(work / 'cli.jpg') as out, Image.open(work / 'in.jpg') as source:
            assert bool(out.info.get('progressive')) == (method == 'progressive')
            assert out.quantization == source.quantization
    for bad in ['Progressive', '1', '']:
        proc = subprocess.run([exe, 'convert', 'in.png', 'bad-out.jpg', '--jpeg-format', bad],
                              cwd=work, capture_output=True, text=True)
        assert proc.returncode == 2 and '--jpeg-format' in proc.stderr
        assert 'expected baseline, optimized or progressive' in proc.stderr
        assert not (work / 'bad-out.jpg').exists()
    print('PhotoCraft convert --jpeg-format behavior and CLI quality scale OK')
