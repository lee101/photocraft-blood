"""Compare sparse path strokes on a large document, including PNG output."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

from check_fx import binary

builds = [Path(p).resolve() for p in sys.argv[1:]] or [binary]
line = dict(knots=[[138, 196], [620, 131], [1260, 647], [1872, 1298]], closed=False)
ops = [dict(op='path.set', path=dict(subpaths=[line]))]
for size in [6, 14, 32, 64]*3:
    ops += [dict(op='path.stroke', color='#f28b51', opacity=54, hardness=0.5, size=size),
            dict(op='path.transform', translateX=5, translateY=6)]
ops.append(dict(op='save', path='stroke.png'))

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder/'job.json').write_text(json.dumps(dict(width=2048, height=1536, commands=ops)))
    times = {exe: [] for exe in builds}
    reference = None
    for trial in range(6):
        for exe in (builds if trial % 2 else builds[::-1]):
            start = time.perf_counter()
            subprocess.run([exe, '--script', 'job.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
            elapsed = time.perf_counter()-start
            data = (folder/'stroke.png').read_bytes()
            if reference is None:
                reference = data
            assert data == reference
            if trial:
                times[exe].append(elapsed*1000)
    for exe, samples in times.items():
        print(exe.name, 'median ms', round(statistics.median(samples), 1))
