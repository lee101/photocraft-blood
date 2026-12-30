// PhotoCraft warp.rs: Bernstein basis and oriented triangle coordinates.
pub fn cube(t: f64) -> f64 {
    t * t * t
}
pub fn inner(a: f64, b: f64) -> f64 {
    3.0 * a * a * b
}
pub fn blend(a: f64, b: f64, t: f64) -> f64 {
    a + (b - a) * t
}
pub fn cross(ax: f64, ay: f64, bx: f64, by: f64) -> f64 {
    ax * by - bx * ay
}
pub fn triangle(a: f64, b: f64, c: f64, u: f64, v: f64) -> f64 {
    (1.0 - u - v) * a + u * b + v * c
}
