// PhotoCraft placing.rs: keep the mean of the four placed corners.
pub fn origin(a: f64, b: f64, c: f64, d: f64, size: f64) -> f64 {
    (a + b + c + d) / 4.0 - size / 2.0
}
