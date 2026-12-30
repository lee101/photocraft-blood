// PhotoCraft transform/per_pixel.rs: Keys crossfade over the last quarter octave.
pub fn fade(fraction: f64) -> f64 {
    (fraction - 0.75) * 4.0
}

pub fn derivative(a: f64, p: f64, g: f64, denom: f64) -> f64 {
    (a - p * g) / denom
}

pub fn spread(a: f64, b: f64, c: f64, d: f64) -> f64 {
    a * a + b * b + c * c + d * d
}
