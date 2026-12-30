"""Portable Smart Filter descriptor and rendered-pixel checks; no Cargo required."""
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from psd_tools import PSDImage
from psd_tools.constants import Tag

from check_fx import fixture, run


def check(folder):
    fixture(folder)
    psd = PSDImage.open(folder / 'fx.psd')
    assert Tag.FILTER_EFFECTS2 in psd.tagged_blocks
    smart = psd[1].smart_object
    assert smart.data == (folder / 'source.png').read_bytes()
    items = smart.low_level.data[b'filterFX'][b'filterFXList']
    assert len(items) == 13 and items[0][b'Fltr'][b'Rds '].value == 3
    assert items[1][b'blendOptions'][b'Md  '].enum == b'screen'
    assert items[1][b'blendOptions'][b'Opct'].value == 65
    Image.new('RGB', (64, 48), '#123456').save(folder / 'new.png')
    run(folder, [
        dict(op='open', path='fx.psd'), dict(op='select_layer', value=1),
        dict(op='layer.smartFilter.clear'), dict(op='filter', value=1),
        dict(op='fill', target='filterMask', color=0xff000000),
        dict(op='brush', target='filterMask', color=0xffffffff,
             x0=10, y0=10, x1=30, y1=10, radius=2),
        dict(op='save', path='a.psd'), dict(op='open', path='a.psd'),
        dict(op='select_layer', value=1), dict(op='save', path='a.png'),
        dict(op='smart.replace', path='new.png'), dict(op='save', path='b.tif', tiff_layers=True),
        dict(op='open', path='b.tif'), dict(op='select_layer', value=1),
        dict(op='filter', target='filterMask', value=1), dict(op='save', path='b.png'),
        dict(op='layer.smartFilter.maskEnabled', value=0), dict(op='save', path='c.png'),
        dict(op='layer.smartFilter.stack', value=0), dict(op='save', path='d.png'),
    ])
    for name, inside, outside in [('a', 'ddbb99', '224466'), ('b', '123456', 'edcba9'),
                                  ('c', 'edcba9', 'edcba9'), ('d', '123456', '123456')]:
        rgb = Image.open(folder / (name + '.png')).convert('RGB')
        for xy, expected in [((20, 10), inside), ((20, 20), outside)]:
            assert bytes(rgb.getpixel(xy)).hex() == expected, (name, xy, rgb.getpixel(xy))
    print('Smart Filters: 13 entries, PSD/TIFF mask pixels, replacement and bypass OK')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        check(Path(tmp))
