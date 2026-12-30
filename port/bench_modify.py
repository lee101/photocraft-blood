"""Time selection operations through PNG export."""
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

from PIL import Image

from check_fx import binary

similar = '--similar' in sys.argv[1:]
wand = '--wand' in sys.argv[1:]
colors = '--range' in sys.argv[1:]
lasso = '--lasso' in sys.argv[1:]
marquee = '--marquee' in sys.argv[1:]
outline = '--outline' in sys.argv[1:]
builds = [Path(p).resolve() for p in sys.argv[1:] if p not in ('--similar', '--wand', '--range', '--lasso', '--marquee', '--outline', '--warp', '--layer-warp', '--smart-warp')] or [binary]
commands = [dict(op='add_layer', name='Ink'), dict(op='load', path='ink.png'),
            dict(op='select_rect', x0=125, y0=110, x1=1820, y1=1356),
            dict(op='select_ellipse', x0=411, y0=294, x1=1440, y1=1231, value=2),
            dict(op='select.modify.feather', radius=10),
            dict(op='select.modify.smooth', radius=40),
            dict(op='layer.layerMask.revealSelection'), dict(op='save', path='out.png')]

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    if '--layer-warp' in sys.argv[1:] or '--smart-warp' in sys.argv[1:]:
        tile = bytes(c for y in range(256) for x in range(256)
                     for c in (x, y, (x*7+y*11) % 256, 75+(x+y) % 181))
        ink = Image.frombytes('RGBA', (2048, 1536), tile*48)
        commands[2:-1] = [dict(op='edit.transform.warp', style='flag', bend=50)]
        if '--smart-warp' in sys.argv[1:]:
            commands = [dict(op='smart.place', path='ink.png',
                             quad=[300, 250, 1670, 215, 1812, 1355, 201, 1244]),
                        dict(op='layer.smartObjects.warp', style='cylinder',
                             values=[310, 1270, 1720, 242, .2, .25, .6]),
                        dict(op='save', path='out.png')]
    elif '--warp' in sys.argv[1:]:
        ink = Image.new('RGB', (2048, 1536), '#194b91')
        commands[2:6] = [dict(op='select.rect', x=45, y=125, width=1827, height=1326, ellipse=True),
                         dict(op='select.transformSelection', style='flag', bend=50)]
    elif outline:
        ink = Image.new('RGB', (2048, 1536), '#194b91')
        commands[2:6] = [dict(op='select.rect', x=45, y=125, width=1827, height=1326, ellipse=True)]
        for dx, dy in [(100, 20), (-250, -200), (33, 56), (98, 165)]:
            commands.insert(-2, dict(op='select.transformSelection', dx=dx, dy=dy))
    elif marquee:
        ink = Image.new('RGB', (2048, 1536), '#194b91')
        commands[2:6] = [dict(op='select.rect', x=10+i*56, y=10+i*32,
                              width=2028-i*112, height=1516-i*64,
                              ellipse=True, mode='add' if i % 2 == 0 else 'subtract')
                         for i in range(10)]
    elif lasso:
        ink = Image.new('RGB', (2048, 1536), '#194b91')
        points = [[1024 + math.cos(i*math.pi/720)*820, 768 + math.sin(i*math.pi/720)*550]
                  for i in range(1440)]
        commands[2:6] = [dict(op='select.lasso', points=points, feather=64)]
    elif colors:
        commands[2:6] = [dict(op='select.colorRange', points=[[32, 15], [180, 70]],
                              fuzziness=54, sampleAllLayers=False)]
        tile = bytes(c for y in range(256) for x in range(256)
                     for c in (x, y, (x*17+y*11) % 256))
        ink = Image.frombytes('RGB', (2048, 1536), tile*48)
    elif wand:
        ink = Image.new('RGB', (2048, 1536), '#194b91')
        commands[2:6] = []
        for i in range(12):
            x, y = 50+(i%4)*500, 60+(i//4)*500
            ink.paste('#aba632', (x, y, x+285, y+320))
            commands.insert(-2, dict(op='select.magicWand', x=x+50, y=y+50))
    elif similar:
        commands[2:6] = [dict(op='select_rect', x0=0, y0=0, x1=767, y1=1535),
                         dict(op='select.similar', tolerance=12)]
        row = bytes(v for x in range(2048) for v in
                    (x % 256, (x*37) % 256, (x*13) % 256 if x < 768 else (x*53) % 256))
        ink = Image.frombytes('RGB', (2048, 1536), row*1536)
    else:
        ink = Image.new('RGBA', (2048, 1536), '#199d66')
    ink.save(folder/'ink.png')
    (folder/'job.json').write_text(json.dumps(dict(width=2048, height=1536, background=0, commands=commands)))
    times = {exe: [] for exe in builds}
    reference = None
    for trial in range(6):
        for exe in (builds if trial % 2 else builds[::-1]):
            (folder/'out.png').unlink(missing_ok=True)
            start = time.perf_counter()
            subprocess.run([exe, '--script', 'job.json'], cwd=folder, check=True, stdout=subprocess.DEVNULL)
            elapsed = time.perf_counter()-start
            data = (folder/'out.png').read_bytes()
            if reference is None:
                reference = data
            assert data == reference
            if trial:
                times[exe].append(elapsed*1000)
    for exe, samples in times.items():
        print(exe.name, 'median ms', round(statistics.median(samples), 1))
