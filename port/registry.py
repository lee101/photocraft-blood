"""Audit Rust sources from PhotoCraft's locked crates.io archives, without building them."""
import concurrent.futures
import hashlib
import io
import pathlib
import subprocess
import sys
import tarfile
import tomllib

root = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
out.mkdir(exist_ok=True)
cache = pathlib.Path.home() / ".cargo/registry/cache"
packages = tomllib.loads((root / "Cargo.lock").read_text())["package"]


def unpack(pkg):
    name = pkg["name"]
    prefix = f"{name}-{pkg['version']}"
    archive = prefix + ".crate"
    local = next(cache.glob("index.crates.io-*/" + archive), None)
    data = local.read_bytes() if local else subprocess.check_output([
        "curl", "-fsSL", "--retry", "3", f"https://static.crates.io/crates/{name}/{archive}"
    ])
    if hashlib.sha256(data).hexdigest() != pkg["checksum"]:
        raise ValueError(prefix)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as src:
        for member in src:
            if member.isfile() and member.name.endswith(".rs"):
                src.extract(member, out, filter="data")


with concurrent.futures.ThreadPoolExecutor(6) as pool:
    list(pool.map(unpack, [p for p in packages if p.get("source", "").startswith("registry+")]))
subprocess.run(["rust2blood", "audit", str(out)], check=True)
