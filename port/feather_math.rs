// Specialize PhotoCraft vector/src/feather.rs to validated pixel radii.
pub fn variance(px: f64, small: f64) -> f64 {
    px * px + small / 6.0
}

pub fn end_weight(r: f64, v: f64) -> f64 {
    let n = 2.0 * r + 1.0;
    n * (r * (r + 1.0) / 3.0 - v) / (2.0 * v - 2.0 * (r + 1.0) * (r + 1.0))
}
