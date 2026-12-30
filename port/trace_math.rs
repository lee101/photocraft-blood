// Axis projections of PhotoCraft vector/src/trace.rs::bezier_d1, bezier_d2,
// generate_free. Preserve expression order for near-singular fits.
pub fn d1(a: f64, b: f64, c: f64, d: f64, t: f64) -> f64 {
    let mt = 1.0 - t;
    let q0 = (b - a) * 3.0;
    let q1 = (c - b) * 3.0;
    let q2 = (d - c) * 3.0;
    q0 * (mt * mt) + q1 * (2.0 * mt * t) + q2 * (t * t)
}

pub fn d2(a: f64, b: f64, c: f64, d: f64, t: f64) -> f64 {
    let r0 = (c - b * 2.0 + a) * 6.0;
    let r1 = (d - c * 2.0 + b) * 6.0;
    r0 * (1.0 - t) + r1 * t
}

pub fn solve(r1: f64, r2: f64, a22: f64, a12: f64, det: f64) -> f64 {
    (r1 * a22 - r2 * a12) * (1.0 / det)
}
