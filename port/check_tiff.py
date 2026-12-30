"""Check native TIFF pixels against Pillow/libtiff. Run after building openshopblood."""
import json
import os
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageCms

exe = Path(__file__).resolve().parents[1] / ('openshopblood.exe' if os.name == 'nt' else 'openshopblood')


def convert(folder, name, layered=False, zip_preview=False, transparency=True):
    commands = [{'op': 'open', 'path': name},
                {'op': 'save', 'path': 'result.TIFF', 'tiff_layers': layered,
                 'tiff_zip': zip_preview, 'tiff_transparency': transparency}]
    (folder / 'convert.json').write_text(json.dumps({'commands': commands}))
    subprocess.run([exe, '--script', 'convert.json'], cwd=folder, check=True)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    for mode in ['RGB', 'RGBA']:
        w, h = 331, 299
        image = Image.frombytes(mode, (w, h), random.Random(19).randbytes(w*h*len(mode)))
        image.paste(tuple(range(len(mode))), (0, 0, 100, 100))
        expected = image.convert('RGBA').tobytes()
        for codec in ['raw', 'packbits', 'tiff_lzw', 'tiff_adobe_deflate']:
            tags = {317: 2} if codec in ('tiff_lzw', 'tiff_adobe_deflate') else {}
            image.save(work / 'in.tif', compression=codec, tiffinfo=tags)
            with Image.open(work / 'in.tif') as src:
                if tags:
                    assert src.tag_v2[317] == 2 and len(src.tag_v2[273]) > 1
            convert(work, 'in.tif')
            with Image.open(work / 'result.TIFF') as result:
                assert result.size == image.size and result.mode == 'RGBA'
                assert result.tobytes() == expected, (mode, codec)
                assert 37724 not in result.tag_v2
            print(mode, codec, 'OK')
        convert(work, 'in.tif', True)
        with Image.open(work / 'result.TIFF') as result:
            assert result.tobytes() == expected
            assert result.tag_v2[37724].startswith(b'Adobe Photoshop Document Data Block\0' b'8BIMLayr')
        for alpha in [False, True]:
            convert(work, 'in.tif', True, True, alpha)
            with Image.open(work / 'result.TIFF') as result:
                assert result.tag_v2[259] == 8 and len(result.tag_v2[273]) > 1
                white = Image.new('RGBA', image.size, 'white')
                matte = Image.alpha_composite(white, image.convert('RGBA')).convert('RGB')
                assert result.tobytes() == (expected if alpha else matte.tobytes())
        print(mode, 'layered composites: raw, multi-strip ZIP, white matte OK')
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    image.save(work / 'profile.tif', icc_profile=profile)
    for layered in (False, True):
        convert(work, 'profile.tif', layered, True)
        with Image.open(work / 'result.TIFF') as result:
            assert result.info['icc_profile'] == profile
            assert result.tobytes() == expected
    print('RGB profile bytes retained in flat and layered TIFF')
