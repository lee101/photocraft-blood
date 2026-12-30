"""Compare the editor against the pinned upstream RGB8 Rust reference, no Cargo tree required."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
pc = root.parent / "photocraft/crates"
rs = (pc / "color/src/blend.rs").read_text()
compose = (pc / "compose/src/composite.rs").read_text()
blend = (root / "src/blend.blood").read_text()
modes = re.findall(r"^    (\w+),$", blend.split("pub enum BlendMode {")[1].split("}")[0], re.M)
reference = (
    "#[derive(Clone,Copy)]\n"
    + rs[rs.index("pub enum BlendMode"):rs.index("/// Parse legacy")]
    + rs[rs.index("pub fn blend_channel("):rs.index("/// [`blend_rgb`] for 32-bit")]
    + compose[compose.index("pub(crate) fn dissolve_noise"):].split("\n}")[0]
    + "\n}\nfn main(){use BlendMode::*; let modes=[" + ",".join(modes) + "];"
    + """
    let mut out = Vec::new();
    for mode in modes {
        for i in 0u32..65536 {
            let d = [i >> 8, (i*43)%256, 255-(i>>8)].map(|v| v as f32/255.);
            let s = [i%256, (i*13)%256, i>>8].map(|v| v as f32/255.);
            let rgb = if matches!(mode, Dissolve) {
                if dissolve_noise((i%257) as i32,(i/257) as i32) < s[0] {s} else {d}
            } else { blend_rgb_8bit(mode,d,s) };
            out.extend(rgb.map(|v| (v*255.).round() as u8));
        }
    }
    std::fs::write("ref",out).unwrap();
}
"""
)
driver = """
namespace openshopblood
pub fn main() -> u8 {
    provide { std.sys.Host } {
        let out = std.bytes.Bytes.with_capacity(65536u64 * 3u64 * BLEND_MODE_COUNT.to_u64())
        for id in 0i32..BLEND_MODE_COUNT {
            let mode = blend_mode_from_i32(id)
            for i in 0u32..65536u32 {
                let d = 0xff000000u32 | ((i >> 8) << 16) | (((i * 43u32) % 256u32) << 8) | (255u32 - (i >> 8))
                let alpha = if mode == .Dissolve { i % 256u32 } else { 255u32 }
                let s = (alpha << 24) | ((i % 256u32) << 16) | (((i * 13u32) % 256u32) << 8) | (i >> 8)
                let rgb = composite_at_pixel(d, s, mode, i.to_u64(), 257)
                for k in 0u32..3u32 { out.push_byte(((rgb >> (16u32 - 8u32 * k)) & 255u32).to_u8()) }
            }
        }
        let bytes = std.bytes.Bytes.into_vec(move out)
        std.sys.Fs.write("actual", bytes) catch { _ => return 1u8 }
        0u8
    }
}
"""
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    (work / "oracle.rs").write_text(reference)
    (work / "blend.blood").write_text(blend)
    (work / "main.blood").write_text(driver)
    (work / "package.blood").write_text('Package { name: "openshopblood", entry: "openshopblood.main" }')
    for cmd in (["rustc", "--edition=2024", "oracle.rs"], ["./oracle"],
                ["blood", "build", "-o", "sample"], ["./sample"]):
        subprocess.run(cmd, cwd=work, check=True)
    ref, actual = ((work / name).read_bytes() for name in ("ref", "actual"))
    size = 65536 * 3
    assert len(ref) == len(actual) == size * len(modes)
    failures = []
    for i, mode in enumerate(modes):
        section = slice(i * size, (i + 1) * size)
        delta = [abs(a-b) for a, b in zip(ref[section], actual[section])]
        if max(delta):
            print(mode, "max", max(delta), "nonexact", sum(x > 0 for x in delta))
        if max(delta) > 1:
            failures.append(mode)
    if failures:
        raise SystemExit("Over one channel level: " + ", ".join(failures))
    print(f"{len(modes)} modes x 65536 samples within one channel level")
