"""Measure Fill edits, knockout opacity changes, pixel/vector mask inversions or feathered strokes."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

from PIL import Image, ImageChops

from check_fx import binary

knockout = sys.argv[1:2] == ['--knockout']
feather = sys.argv[1:2] == ['--feather']
vector = sys.argv[1:2] == ['--vector']
mask = vector or feather or sys.argv[1:2] == ['--mask']
builds = [Path(p).resolve() for p in sys.argv[2 if knockout or mask else 1:]] or [binary]


def execute(folder, exe, commands):
    job = dict(width=1024, height=768, commands=commands)
    (folder / 'run.json').write_text(json.dumps(job))
    start = time.perf_counter()
    subprocess.run([exe, '--script', 'run.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
    return (time.perf_counter() - start) * 1000


with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    cover = Image.new('RGBA', (1024, 768), '#1a2b3c')
    cover.paste((0, 0, 0, 0), (0, 0, 256, 768))
    cover.save(folder / 'cover.png')
    commands = [dict(op='fill', color=0xff3264ab)]
    for i in range(1, 11):
        commands += [dict(op='add_layer', name=f'Layer {i}'),
                     dict(op='fill', color=0xffdfc3aa + i),
                     dict(op='set_blend_mode', value=2 if i % 2 else 1),
                     dict(op='set_opacity', value=32)]
    commands += [dict(op='add_layer', name='Cover'), dict(op='load', path='cover.png'),
                 dict(op='save', path='stack.psd')]
    if knockout or mask:
        cover = Image.new('RGBA', cover.size, '#1a2b3c' if mask else '#f8c284')
        cover.putalpha(Image.frombytes('L', cover.size, bytes(range(256))*3072))
        cover.save(folder / 'shape.png')
        commands = [dict(op='fill', color=0xff3264ab), dict(op='set_locked', value=1),
                    dict(op='add_layer', name='Cover'), dict(op='fill', color=0xff1a2b3c),
                    dict(op='add_layer', name='Shape'), dict(op='load', path='shape.png'),
                    dict(op='layer.layerStyle.blendingOptions', knockout='deep', fillOpacity=0),
                    dict(op='save', path='stack.psd')]
        if mask:
            commands = [dict(op='fill', color=0xff3264ab), dict(op='add_layer', name='Shape'),
                        dict(op='load', path='shape.png'), dict(op='layer.layerMask.fromTransparency'),
                        dict(op='save', path='stack.psd')]
    if vector:
        commands[2:4] = [dict(op='fill', color=0xff1a2b3c),
                         dict(op='layer.vectorMask.add', path=dict(subpaths=[dict(knots=[
                             dict(anchor=[80, 400], out=[0, 0]), [800, 60], [900, 690], [90, 600]])])),
                         dict(op='layer.vectorMask.edit', feather=6.5)]
    execute(folder, builds[0], commands)
    job = [dict(op='open', path='stack.psd'), dict(op='select_layer', value=10)]
    job += [dict(op='set_fill_opacity', value=5 * i) for i in range(1, 20)]
    if knockout:
        job[1]['value'] = 2
        for step in job[2:]:
            step['op'] = 'set_opacity'
    if mask:
        job = [job[0], dict(op='select_layer', value=1)]
        if vector:
            job += [dict(op='layer.vectorMask.edit', invert=True) for _ in range(20)]
        elif feather:
            job.append(dict(op='layer.layerMask.edit', feather=6.5))
            job += [dict(op='brush', target='layerMask', x0=200, x1=245, y0=32*i, y1=32*i,
                         radius=12, color=0xff000000) for i in range(1, 20)]
        else:
            job += [dict(op='invert_rgb', target='layerMask') for _ in range(19)]
    job.append(dict(op='save', path='out.png'))
    samples = {exe: [] for exe in builds}
    baseline = None
    for trial in range(6):
        for exe in (builds if trial % 2 else builds[::-1]):
            elapsed = execute(folder, exe, job)
            rgb = Image.open(folder / 'out.png').convert('RGB')
            if vector:
                assert rgb.getpixel((450, 450)) == (26, 43, 60) and rgb.getpixel((0, 0)) == (50, 100, 171)
            elif feather:
                assert rgb.getpixel((220, 32))[2] > 150 and rgb.getpixel((220, 700))[2] < 90
            elif mask:
                assert rgb.getpixel((0, 0)) == (26, 43, 60) and rgb.getpixel((255, 0)) == (50, 100, 171)
            elif knockout:
                assert rgb.getpixel((0, 0)) == (26, 43, 60) and rgb.getpixel((255, 0)) == (49, 97, 165)
            else:
                assert rgb.getpixel((500, 0)) == (26, 43, 60) and rgb.getpixel((0, 0)) != (26, 43, 60)
            if baseline is None:
                baseline = rgb
            assert ImageChops.difference(baseline, rgb).getbbox() is None
            if trial:
                samples[exe].append(elapsed)
    for exe, values in samples.items():
        print(exe.name, 'median ms', round(statistics.median(values), 1))
