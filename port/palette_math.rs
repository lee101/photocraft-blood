// PhotoCraft doc/src/mode.rs, io/src/palette_map.rs and color/src/convert.rs.
pub fn distance(r: f32, g: f32, b: f32) -> f32 {
    r * r + g * g + b * b
}

pub fn black(r: f32, g: f32, b: f32, alpha: f32) -> bool {
    (r + g + b) / 3.0 * alpha + (1.0 - alpha) < 0.5
}

pub fn gray(r: f32, g: f32, b: f32) -> f32 {
    0.299 * r + 0.587 * g + 0.114 * b
}
