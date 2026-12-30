"""Run the PSD cross-reader in an isolated Cargo package with PhotoCraft's pinned craft-libs."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
libs = root.parent / 'photocraft-deps/craft-libs'
rev = subprocess.check_output(['git', '-C', libs, 'rev-parse', 'HEAD'], text=True).strip()
if rev != 'a7a019e1a4b923a2cd3d75f367214e3d56f92c6f':
    raise SystemExit('expected the craft-libs revision from PhotoCraft 364af956')
exe = root / ('openshopblood.exe' if os.name == 'nt' else 'openshopblood')
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    dependency = json.dumps(str(libs / 'crates/psd'), ensure_ascii=False)
    tiff = json.dumps(str(libs / 'crates/tiff'), ensure_ascii=False)
    (work / 'Cargo.toml').write_text(
        '[package]\nname="psd-oracle"\nversion="0.1.0"\nedition="2024"\n'
        f'[dependencies]\ncraft-tiff={{path={tiff}}}\ncraft-psd={{path={dependency}}}\n'
    )
    (work / 'src').mkdir()
    (work / 'src/main.rs').write_bytes((root / 'port/psd_oracle.rs').read_bytes())
    subprocess.run(['cargo', 'run', '--quiet', '--', exe], cwd=work, check=True)
