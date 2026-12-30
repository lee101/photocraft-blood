"""Shared Blood Windows IR generation and AMD64 object checks."""
from pathlib import Path
import subprocess


root = Path(__file__).resolve().parents[1]
target = 'x86_64-pc-windows-msvc'


def run(*args, cwd=root, **kwargs):
    return subprocess.run(args, cwd=cwd, check=True, **kwargs)


def compile_objects(ir, triple=target):
    run('blood', 'build', '--target', target, '--emit', 'ir', '-o', ir)
    shards = sorted(ir.glob('*.ll'))
    if not shards:
        raise SystemExit('Missing Windows IR')
    for shard in shards:
        if f'target triple = "{target}"' not in shard.read_text(encoding='utf-8'):
            raise SystemExit(f'Incorrect target: {shard.name}')
    run('clang', '--target=' + triple, '-Wno-override-module', '-c', *(s.name for s in shards), cwd=ir)
    objects = []
    for shard in shards:
        obj = shard.with_suffix('.o')
        if not obj.exists():
            obj = shard.with_suffix('.obj')
        if obj.read_bytes()[:2] != b'\x64\x86':
            raise SystemExit(f'Not AMD64 COFF: {obj.name}')
        objects.append(obj)
    print(f'{len(shards)} Windows x64 objects checked')
    return objects
