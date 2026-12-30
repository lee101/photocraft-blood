"""Time selection to work path at several tolerances on a high-resolution cutout."""
from pathlib import Path
import json
import statistics
import subprocess
import sys
import tempfile
import time

from check_fx import binary
from check_trace import records

builds = [Path(p).resolve() for p in sys.argv[1:]] or [binary]
commands = [dict(op='select_ellipse', x0=55, y0=32, x1=1980, y1=1460),
            dict(op='select_ellipse', x0=300, y0=330, x1=1710, y1=1120, value=2)]
for i, tol in enumerate([0.5, 2, 5, 10]):
    commands += [dict(op='select.toWorkPath', tolerance=tol),
                 dict(op='path.rename', to=f'Trace {i}')]
commands += [dict(op='select.toWorkPath', tolerance=3.5), dict(op='save', path='traced.psd')]

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder/'script.json').write_text(json.dumps(dict(width=2048, height=1536, commands=commands)))
    times = {p: [] for p in builds}
    baseline = None
    for trial in range(6):
        for exe in (builds if trial % 2 else builds[::-1]):
            start = time.perf_counter()
            subprocess.run([exe, '--script', 'script.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
            duration = time.perf_counter()-start
            data = (folder/'traced.psd').read_bytes()
            if baseline is None:
                assert sum(r[0] == 0 for r in records(folder/'traced.psd')) == 2
                baseline = data
            assert data == baseline
            if trial:
                times[exe].append(duration*1000)
    for exe, samples in times.items():
        print(exe.name, 'median ms', round(statistics.median(samples), 1))
