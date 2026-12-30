"""Compare stacked shadows on a large document, including PNG output."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

from PIL import Image, ImageDraw

from check_fx import binary

builds = [Path(p).resolve() for p in sys.argv[1:]] or [binary]
ops = [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png'),
       dict(op='layer.layerStyle.dropShadow', size=24, distance=32),
       dict(op='layer.layerStyle.dropShadow', add=True, size=24, distance=60, opacity=20),
       dict(op='layer.layerStyle.innerShadow', size=12, distance=10),
       dict(op='save', path='shadows.png')]

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    ink = Image.new('RGBA', (2048, 1536))
    ImageDraw.Draw(ink).ellipse((650, 380, 1400, 1150), fill='#244cb0')
    ink.save(folder/'ink.png')
    (folder/'job.json').write_text(json.dumps(dict(width=2048, height=1536, commands=ops)))
    times = {exe: [] for exe in builds}
    reference = None
    for trial in range(6):
        for exe in (builds if trial % 2 else builds[::-1]):
            start = time.perf_counter()
            subprocess.run([exe, '--script', 'job.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
            elapsed = time.perf_counter()-start
            data = (folder/'shadows.png').read_bytes()
            if reference is None:
                reference = data
            assert data == reference
            if trial:
                times[exe].append(elapsed*1000)
    for exe, samples in times.items():
        print(exe.name, 'median ms', round(statistics.median(samples), 1))
