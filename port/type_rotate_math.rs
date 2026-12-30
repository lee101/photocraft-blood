// PhotoCraft crates/text/src/layout/vertical.rs and cjk.rs.
// The bundled faces have no vertical alternates for these punctuation forms.
pub fn alternate(c: u32) -> bool {
    (c >= 0x2014 && c <= 0x2016) || c == 0x2025 || c == 0x2026 ||
    c == 0x2329 || c == 0x232a || (c >= 0x3008 && c <= 0x3011) ||
    (c >= 0x3014 && c <= 0x301f) || c == 0x3030 || c == 0x30a0 ||
    c == 0x30fc || (c >= 0xfe59 && c <= 0xfe5e) || c == 0xff08 ||
    c == 0xff09 || c == 0xff0d || (c >= 0xff1a && c <= 0xff1e) ||
    c == 0xff3b || c == 0xff3d || c == 0xff3f || (c >= 0xff5b && c <= 0xff60) ||
    c == 0xffe3 || (c >= 0xff61 && c <= 0xffdc)
}

pub fn upright(c: u32) -> bool {
    c == 167 || c == 169 || c == 174 || c == 177 || (c >= 188 && c <= 190) ||
    c == 215 || c == 247 || (c >= 0x1100 && c <= 0x11ff) ||
    (c >= 0x2e80 && c <= 0x2fdf) || (c >= 0x3000 && c <= 0x4dbf) ||
    (c >= 0x4e00 && c <= 0x9fff) || (c >= 0xa960 && c <= 0xa97f) ||
    (c >= 0xac00 && c <= 0xd7ff) || (c >= 0xf900 && c <= 0xfaff) ||
    (c >= 0xfe10 && c <= 0xfe1f) || (c >= 0xfe30 && c <= 0xfe4f) ||
    (c >= 0xff00 && c <= 0xff64) || (c >= 0xffe0 && c <= 0xffef) ||
    (c >= 0x1b000 && c <= 0x1b16f) || (c >= 0x1f000 && c <= 0x1faff) ||
    (c >= 0x20000 && c <= 0x3ffff)
}

pub fn centre(ascent: f32, descent: f32, size: f32, units: f32) -> f32 {
    let scale = size / units;
    (ascent * scale + descent * scale) * 0.5
}
