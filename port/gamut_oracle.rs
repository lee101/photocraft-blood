// Sample the built-in sRGB -> coated CMYK proof check at its own grid knots.
use craft_cms::{Builtin, GamutCheck};
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let check = GamutCheck::new(
        Builtin::Srgb.profile(),
        Builtin::CoatedCmyk.profile(),
        craft_cms::gamut::DEFAULT_THRESHOLD,
    ).unwrap();
    let mut data = Vec::with_capacity(33 * 33 * 33 * 4);
    for r in 0..=32 {
        for g in 0..=32 {
            for b in 0..=32 {
                let rgb = [r, g, b].map(|v| v as f32 / 32.0);
                data.extend(check.delta_e(&rgb).unwrap().to_le_bytes());
            }
        }
    }
    fs::write(folder.join("gamut.f32"), data).unwrap();
}
