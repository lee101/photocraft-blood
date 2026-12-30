// PhotoCraft algo/src/denoise.rs: preserve f32 rounding in the two guided filters.
pub fn covariance(product: f32, a: f32, b: f32) -> f32 {
    product - a * b
}

pub fn guided(value: f32, a: f32, guide: f32, b: f32, amount: f32) -> f32 {
    value + (a * guide + b - value) * amount
}

pub fn green(luma: f32, r: f32, b: f32) -> f32 {
    (luma - 0.299 * r - 0.114 * b) / 0.587
}

pub fn excess(p1: f32, p0: f32, q0: f32, q1: f32) -> f32 {
    q0 - p0 - ((p0 - p1) + (q1 - q0)) / 2.0
}

pub fn fade(value: f32, delta: f32, brightness: f32, coverage: f32) -> f32 {
    value - (delta - brightness) * (1.0 - coverage)
}
