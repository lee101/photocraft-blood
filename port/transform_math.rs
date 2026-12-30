// Homography cofactors and Keys cubic (-0.75), photocraft-algo transform.rs.
pub fn minor(a: f64, b: f64, c: f64, d: f64) -> f64 {
    a * d - b * c
}
pub fn near(x: f64) -> f64 {
    1.25 * x * x * x - 2.25 * x * x + 1.0
}
pub fn far(x: f64) -> f64 {
    (0.0 - 0.75) * (x * x * x - 5.0 * x * x + 8.0 * x - 4.0)
}
pub fn edge(distance: f64, extent: f64) -> f64 {
    let v = distance / extent + 0.5;
    if v < 0.0 { return 0.0; }
    if v > 1.0 { return 1.0; }
    v
}
