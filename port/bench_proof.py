"""Time an RGB8 display proof, including PNG load and preview export."""
from pathlib import Path
import json
import statistics
import subprocess
import sys
import tempfile
import time

from PIL import Image

from check_fx import binary

builds = [Path(p).resolve() for p in sys.argv[1:]] or [binary]
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    row = bytes(c for x in range(2048) for c in (x % 256, x//8, (x*17) % 256))
    Image.frombytes('RGB', (2048, 1536), row*1536).save(folder/'sheet.png')
    steps = [dict(op='load', path='sheet.png'), dict(op='view.proofSetup'),
             dict(op='view.savePreview', path='proof.png')]
    (folder/'job.json').write_text(json.dumps(dict(width=2048, height=1536, commands=steps)))
    times = {exe: [] for exe in builds}
    ref = None
    for trial in range(6):
        for exe in (builds if trial % 2 else builds[::-1]):
            (folder/'proof.png').unlink(missing_ok=True)
            start = time.perf_counter()
            subprocess.run([exe, '--script', 'job.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
            elapsed = time.perf_counter()-start
            data = (folder/'proof.png').read_bytes()
            if ref is None:
                ref = data
            assert ref == data
            if trial:
                times[exe].append(elapsed*1000)
    for exe, samples in times.items():
        print(exe.name, 'median ms', round(statistics.median(samples), 1))
