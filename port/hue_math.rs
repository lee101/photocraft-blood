// Adapted from PhotoCraft compose/src/adjust/color.rs.
pub fn lighter(x: f32, l: f32) -> f32 {
    x + (1.0 - x) * l
}

pub fn darker(x: f32, l: f32) -> f32 {
    x * (1.0 + l)
}

pub fn rising(p: f32, q: f32, t: f32) -> f32 {
    p + (q - p) * 6.0 * t
}

pub fn falling(p: f32, q: f32, t: f32) -> f32 {
    p + (q - p) * (2.0 / 3.0 - t) * 6.0
}

pub fn boost(w: f64, fade: f64, ease: f64, full: f64) -> f64 {
    w * (fade - 1.0) + ease * (full - fade)
}
