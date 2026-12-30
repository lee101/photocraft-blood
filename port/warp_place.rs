// PhotoCraft place_source_sampled: warp in source coordinates, then place.
pub fn affine(a: f64, b: f64, t: f64, x: f64, y: f64) -> f64 {
    a * x + b * y + t
}

pub fn depth(d: f64, sx: f64, sy: f64) -> f64 {
    d * (sy / sx)
}
