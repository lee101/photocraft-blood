pub fn tw_quad(a: f64, b: f64, c: f64, t: f64) -> f64 {
    let s = 1.0 - t;
    s * s * a + 2.0 * s * t * b + t * t * c
}

pub fn tw_curve_squared(dx: f64, dy: f64) -> f64 {
    dx * dx + dy * dy
}
