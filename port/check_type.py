"""Check editable PSD type and layer pixels independently using psd-tools 1.29."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from psd_tools import PSDImage

root = Path(__file__).resolve().parents[1]
binary = root / ('openshopblood.exe' if os.name == 'nt' else 'openshopblood')


def run(folder, commands):
    job = dict(width=512, height=240, commands=commands)
    (folder / 'type.json').write_text(json.dumps(job))
    subprocess.run([binary, '--script', 'type.json'], cwd=folder, check=True)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    run(work, [
        dict(op='type.create', text='Café (déjà)\r\nПривет', size=48, x=32, y=63,
             font='Inter-SemiBold', color=0xff8342bb, italic=True, tracking=20),
        dict(op='type.create', box=[400, 12, 100, 205], text='Mono', size=32,
             orientation='vertical', font='JetBrainsMono-Regular'),
        dict(op='save', path='live.psd'),
    ])
    doc = PSDImage.open(work / 'live.psd')
    point, box = doc[1], doc[2]
    assert point.kind == box.kind == 'type'
    assert point.text == 'Café (déjà)\rПривет' and box.text == 'Mono'
    assert point.transform == (1, 0, 0, 1, 32, 63)
    assert point.text_type == 0 and box.text_type == 1
    assert point.resource_dict['FontSet'][0]['Name'].value == 'Inter-SemiBold'
    style = point.engine_dict['StyleRun']['RunArray'][0]['StyleSheet']['StyleSheetData']
    assert style['FontSize'] == 48 and style['Tracking'] == 20 and style['FauxItalic']
    assert box.engine_dict['Rendered']['Shapes']['WritingDirection'] == 2
    assert point.topil().getbbox() and box.topil().getbbox()
    doc.save(work / 'external.psd')
    run(work, [
        dict(op='open', path='external.psd'), dict(op='select_layer', value=1),
        dict(op='type.edit', text='Résumé'), dict(op='type.setStyle', size=44),
        dict(op='type.setColor', color=0xffaa2255), dict(op='save', path='edited.psd'),
        dict(op='type.rasterize'), dict(op='save', path='pixels.psd'),
        dict(op='invert_rgb'), dict(op='save', path='inverse.psd'),
        dict(op='open', path='edited.psd'), dict(op='resize_image', width=768, height=360),
        dict(op='save', path='scaled.psd'),
    ])
    edited = PSDImage.open(work / 'edited.psd')
    pixels = PSDImage.open(work / 'pixels.psd')
    assert edited[1].text == 'Résumé' and edited[2].text == 'Mono'
    assert edited[1].topil().tobytes() != point.topil().tobytes()
    assert edited[2].topil().tobytes() == box.topil().tobytes()
    assert pixels[1].kind == 'pixel' and pixels[2].kind == 'type'
    assert pixels.topil().tobytes() == edited.topil().tobytes()
    inverse = PSDImage.open(work / 'inverse.psd')
    assert inverse.topil().tobytes() != pixels.topil().tobytes()
    scaled = PSDImage.open(work / 'scaled.psd')
    assert scaled.size == (768, 360) and scaled[1].text == 'Résumé'
    assert scaled[1].transform[-2:] == (48, 94.5)
    assert scaled[1].engine_dict['StyleRun']['RunArray'][0]['StyleSheet']['StyleSheetData']['FontSize'] == 66
    print('psd-tools: editable point and vertical box type, external rewrite, edit and rasterization OK')
