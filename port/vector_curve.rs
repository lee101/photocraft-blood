// PhotoCraft vector/src/flatten.rs::eval, projected onto one axis.
pub fn axis(p0: f64, c1: f64, c2: f64, p1: f64, t: f64) -> f64 {
    let mt = 1.0 - t;
    let a = mt * mt * mt;
    let b = 3.0 * mt * mt * t;
    let c = 3.0 * mt * t * t;
    let d = t * t * t;
    a * p0 + b * c1 + c * c2 + d * p1
}
