"""Time repeated geometry and color edits with a full-resolution PNG check."""
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

from check_fx import binary

builds = [Path(p).resolve() for p in sys.argv[1:]] or [binary]
ops = [dict(op='shape.create', kind='roundedRect', rect=[50, 27, 1456, 985],
            radii=[20, 110, 160, 13], fill='#5a68fe')]
for i in range(6):
    ops += [dict(op='shape.edit', radii=[i*20, 70, 220, i*13], move=[24, 32]),
            dict(op='shape.edit', fill=['#fa9571', '#8d65af'][i % 2])]
if os.getenv('TEXTURE'):
    ops = [dict(op='shape.create', kind='ellipse', rect=[40, 35, 1930, 1420],
                fill=dict(pattern='Paper Noise', scale=50),
                stroke=dict(width=39, opacity=70, fill=dict(pattern='Weave', scale=200))),
           dict(op='shape.edit', move=[13, 20])]
elif os.getenv('PATTERN'):
    ops = [dict(op='layer.newFillLayer.pattern', pattern='Paper Noise', scale=200),
           dict(op='layer.fill.pattern.set', scale=50, phase=[0.25, -0.75])]
elif os.getenv('PAINT'):
    ops = [dict(op='layer.newFillLayer.gradient', method='smooth',
                stops=[[0, '#422867'], [0.375, '#fa8055'], [1, '#00dfc6']])]
    for i in range(12):
        ops.append(dict(op='gradient.fill.set', angle=(i % 2)*90, scale=110-i))
elif os.getenv('ALIGNED'):
    ops = [dict(op='shape.create', kind='roundedRect', rect=[15.25, 23.5, 1900.5, 1400.25],
                useAlignedRendering=True, radius=95)]
    for i in range(12):
        ops.append(dict(op='shape.edit', radius=30+i*15, move=[0.25, -0.5]))
elif os.getenv('RAMP'):
    ops = [dict(op='shape.create', kind='roundedRect', rect=[10, 23, 1945, 1430], radius=95)]
    for i in range(12):
        ramp = dict(stops=[[0, '#422867'], [0.375, '#fa8055'], [1, '#00dfc6']],
                    angle=(i % 2)*90, scale=110-i, midpoints=[0.35, 0.65], opacityStops=[[0, 0.4], [1, 1]])
        ops.append(dict(op='shape.edit', fill=dict(gradient=ramp)))
elif os.getenv('OUTLINE'):
    ops = [dict(op='shape.create', kind='ellipse', rect=[105, 155, 1460, 1060], fill=None,
                stroke=dict(color='#bf5333', width=8, cap='round', dashes=[4, 2]))]
    for i in range(12):
        ops.append(dict(op='shape.edit', stroke=dict(width=9+i, dashOffset=i/4)))
if os.getenv('TYPE_PATH'):
    text = '\n'.join(['OpenShop Blood 012345'] * int(os.getenv('TYPE_LINES', '3')))
    ops = [dict(op='type.create', text=text, font='Inter-Regular', x=75, y=95, size=56,
                color=0xff285890), dict(op='type.convertToShape')]
ops.append(dict(op='save', path='shape.png'))
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    if os.getenv('FILL_IMPORT'):
        setup = [dict(op='layer.newFillLayer.gradient', method='smooth', style='diamond', angle=37,
                      stops=[[0, '#422867'], [0.375, '#fa8055'], [1, '#00dfc6']]),
                 dict(op='save', path='gradient.psd')]
        (folder/'setup.json').write_text(json.dumps(dict(width=2048, height=1536, commands=setup)))
        subprocess.run([builds[0], '--script', 'setup.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
        ops = [dict(op='open', path='gradient.psd') for _ in range(4)] + [dict(op='save', path='shape.png')]
    (folder/'job.json').write_text(json.dumps(dict(width=2048, height=1536, commands=ops)))
    results = {exe: [] for exe in builds}
    reference = None
    for trial in range(6):
        for exe in (builds if trial % 2 else builds[::-1]):
            start = time.perf_counter()
            subprocess.run([exe, '--script', 'job.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
            elapsed = time.perf_counter()-start
            data = (folder/'shape.png').read_bytes()
            if reference is None:
                reference = data
            assert data == reference
            if trial:
                results[exe].append(elapsed*1000)
    for exe, samples in results.items():
        print(exe.name, 'median ms', round(statistics.median(samples), 1))
