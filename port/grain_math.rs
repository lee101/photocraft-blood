// PhotoCraft paint/src/{procedural,brush,render}.rs scalar kernels.
pub fn smooth(t: f32) -> f32 {
    t * t * (3.0 - 2.0 * t)
}

pub fn shade(v: f32, b: f32, c: f32, divisor: f32) -> f32 {
    if c >= 0.0 { (v + b - 0.5) / divisor + 0.5 } else { (v - 0.5) * (1.0 + c / 2.0) + 0.5 + b }
}

pub fn grain(v: f32, n: f32) -> f32 {
    let hard = if n < v { 1.0 } else { 0.0 };
    v + (hard - v) * 0.15
}

pub fn overlay(v: f32, t: f32, d: f32) -> f32 {
    let mix = if v < 0.5 { 2.0 * v * t } else { 1.0 - 2.0 * (1.0 - v) * (1.0 - t) };
    v + (mix - v) * d
}

pub fn wash(pool: f32, big: f32, rim: f32, small: f32, border: f32, tooth: f32, grain: f32, speck: f32) -> f32 {
    0.74 + pool * 0.16 - big * 0.18 + rim * 0.06 - small * 0.12 + border * 0.05 + tooth * 0.12 + grain * 0.1 + speck
}
