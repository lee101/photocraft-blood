"""Measure a wide path feather with input, selection, pixel mask and PNG export."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

from PIL import Image

from check_fx import binary

builds = [Path(p).resolve() for p in sys.argv[1:]] or [binary]
knots = [dict(anchor=[50, 380], out=[160, 20]),
         {'anchor': [910, 165], 'in': [620, -40]}, [870, 650], [260, 690]]
commands = [dict(op='fill', color=0xff2584c0),
            dict(op='path.set', path=dict(subpaths=[dict(knots=knots)])),
            dict(op='path.toSelection', feather=48),
            dict(op='layer.layerMask.revealSelection'), dict(op='save', path='out.png')]
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder/'run.json').write_text(json.dumps(dict(width=1024, height=768, commands=commands)))
    times = {exe: [] for exe in builds}
    reference = None
    for trial in range(6):
        for exe in (builds if trial % 2 else builds[::-1]):
            start = time.perf_counter()
            subprocess.run([exe, '--script', 'run.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
            elapsed = time.perf_counter() - start
            alpha = Image.open(folder/'out.png').convert('RGBA').getchannel('A')
            assert alpha.getpixel((500, 400)) == 255 and alpha.getpixel((0, 0)) == 0
            if reference is None:
                reference = alpha.tobytes()
            assert alpha.tobytes() == reference
            if trial:
                times[exe].append(elapsed*1000)
    for exe, values in times.items():
        print(exe.name, 'median ms', round(statistics.median(values), 1))
