# /// script
# requires-python = ">=3.10"
# dependencies = ["pefile==2024.8.26"]
# ///
"""Cross-link a Windows x64 test folder on macOS or Linux. No target execution."""
import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile
import zipfile

import pefile

from windows_tools import compile_objects, root, run


SDK = (
    ('SDL', 'SDL2', '2.32.10', 'af347939395a58b365846aaea27391e69f9ec9d4dd650d6ac40802159b418a6e'),
    ('SDL_ttf', 'SDL2_ttf', '2.24.0', '2dea8ea01e04756ead27e196a681034ed71342562a75b512ea279fcdfde83307'),
)


def extract_sdk(work, out, archives):
    for repo, name, version, digest in SDK:
        filename = f'{name}-devel-{version}-VC.zip'
        archive = (archives or work) / filename
        if not archives:
            url = f'https://github.com/libsdl-org/{repo}/releases/download/release-{version}/{filename}'
            run('curl', '--fail', '--location', '--proto', '=https', '--max-time', '120',
                '--silent', '--show-error', '--output', archive, url)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
            raise SystemExit(f'SHA256 mismatch: {filename}')
        with zipfile.ZipFile(archive) as sdk:
            lib = f'{name}-{version}/lib/x64/{name}'
            (work / f'{name}.lib').write_bytes(sdk.read(lib + '.lib'))
            (out / f'{name}.dll').write_bytes(sdk.read(lib + '.dll'))
            (out / f'{name}-LICENSE.txt').write_bytes(sdk.read(f'{name}-{version}/LICENSE.txt'))


def verify(out):
    exports = {}
    imports = {}
    for file in (out / 'SDL2.dll', out / 'SDL2_ttf.dll', out / 'openshopblood.exe'):
        with pefile.PE(str(file)) as pe:
            if pe.FILE_HEADER.Machine != 0x8664 or pe.OPTIONAL_HEADER.Magic != 0x20B:
                raise SystemExit(f'Not AMD64 PE32+: {file.name}')
            if file.suffix == '.dll':
                exports[file.name.lower()] = {e.name for e in pe.DIRECTORY_ENTRY_EXPORT.symbols}
            elif pe.is_dll() or not pe.OPTIONAL_HEADER.AddressOfEntryPoint:
                raise SystemExit('Missing executable entry point')
            imports[file.name] = {i.dll.decode('ascii').lower(): {s.name for s in i.imports}
                                  for i in pe.DIRECTORY_ENTRY_IMPORT}
    if not exports.keys() <= imports['openshopblood.exe'].keys():
        raise SystemExit('Expected dynamic imports of both SDL libraries')
    checked = 0
    for source, libs in imports.items():
        for name, symbols in libs.items():
            if name in exports:
                missing = symbols - exports[name]
                if missing:
                    raise SystemExit(f'{source}: missing {name} exports {missing}')
                checked += len(symbols)
            elif not (name.startswith('api-ms-win-') or name in {
                'kernel32.dll', 'bcrypt.dll', 'ws2_32.dll', 'setupapi.dll', 'winmm.dll',
                'imm32.dll', 'version.dll', 'user32.dll', 'gdi32.dll', 'advapi32.dll',
                'shell32.dll', 'ole32.dll', 'oleaut32.dll', 'msvcrt.dll', 'ucrtbase.dll',
            }):
                raise SystemExit(f'{source}: unbundled dependency {name}')
    print(f'AMD64 PE32+ verified; {checked} SDL imports matched DLL exports')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new output directory')
    parser.add_argument('--archives', type=Path, help='directory with the two pinned VC zips instead of downloading')
    args = parser.parse_args()
    dest = args.output.absolute()
    if dest.exists() or dest.is_symlink():
        parser.error('output already exists; choose a new directory')
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        work = Path(tmp)
        out = work / 'bundle'
        out.mkdir()
        extract_sdk(work, out, args.archives)
        # Blood emits Win64 IR. Lower for the MinGW CRT, not MSVC's _fltused
        # and stack probes, then link Zig's startup and system import libraries.
        objects = compile_objects(work / 'ir', 'x86_64-w64-windows-gnu')
        run('zig', 'cc', '-target', 'x86_64-windows-gnu', '-s', '-o', out / 'openshopblood.exe',
            *objects, 'SDL2.lib', 'SDL2_ttf.lib', '-lbcrypt', '-lws2_32',
            '-lapi-ms-win-core-synch-l1-2-0', '-Wl,--stack,16777216', cwd=work)
        for name in ('NOTICE', 'OFL-Inter.txt', 'OFL-JetBrainsMono.txt'):
            shutil.copyfile(root / name, out / name)
        verify(out)
        out.rename(dest)
    print(f'Linked {dest}; not run. Test on Windows with port/check_windows.py --bundle.')


if __name__ == '__main__':
    main()
