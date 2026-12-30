"""Check Windows objects, run a native build, or smoke-test an existing folder."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

from windows_tools import compile_objects, root, run, target


def smoke(binary):
    (root / 'test-artifacts').mkdir(exist_ok=True)
    run(binary, '--self-test-ui', env={**os.environ, 'SDL_VIDEODRIVER': 'dummy'})
    run(binary, '--bench-type')
    result = run(binary, '--bench', '1', stdout=subprocess.PIPE, text=True)
    print(result.stdout)
    if sum(line.rstrip().endswith('MATCH') for line in result.stdout.splitlines()) != 23:
        raise SystemExit('Benchmark checksum mismatch')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bundle', type=Path, help='test an already linked Windows folder')
    args = parser.parse_args()
    if args.bundle:
        if os.name != 'nt':
            parser.error('Windows is required for bundle execution')
        smoke(args.bundle.resolve() / 'openshopblood.exe')
    else:
        with tempfile.TemporaryDirectory() as tmp:
            compile_objects(Path(tmp) / 'ir')
        if os.name == 'nt':
            binary = root / 'openshopblood.exe'
            run('blood', 'test')
            run('blood', 'build', '--target', target, '-o', binary)
            smoke(binary)
        else:
            print('SKIP Windows native link and desktop tests: requires a Windows host')
