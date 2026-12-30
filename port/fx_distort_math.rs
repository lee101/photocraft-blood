// PhotoCraft crates/algo/src/distort2.rs, non-uniform shear and 8-bit maps.
pub fn hermite(s: f32, p: f32, q: f32, a: f32, b: f32) -> f32 {
    let s2 = s * s;
    let s3 = s2 * s;
    (2.0 * s3 - 3.0 * s2 + 1.0) * p + (s3 - 2.0 * s2 + s) * a
        + (0.0 - 2.0 * s3 + 3.0 * s2) * q + (s3 - s2) * b
}
pub fn shift(level: f32, scale: f32) -> f32 {
    (level * 255.0 - 128.0) / 128.0 * (scale / 100.0 * 128.0)
}
pub fn ripple(amount: f32, wave: f32, extent: f32, divisor: f32) -> f32 {
    amount * wave * extent / divisor
}
// PhotoCraft crates/algo/src/distort.rs
pub fn sphere_mix(radius: f32, weight: f32, target: f32) -> f32 {
    radius + weight * (target - radius)
}
pub fn pinch_scale(amount: f32, falloff: f32) -> f32 {
    1.0 + amount * (0.795 * falloff)
}
pub fn phase(x: i32, y: i32, n: i32, m: i32) -> i32 {
    ((x * n + y * m) % 99 + 99) % 99
}
