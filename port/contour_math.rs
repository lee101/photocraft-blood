// PhotoCraft compose/src/adjust/tone.rs, natural spline per smooth run.
pub fn segment(x: f64, x0: f64, x1: f64, y0: f64, y1: f64, left: f64, right: f64) -> f64 {
    let h = x1 - x0;
    let a = (x1 - x) / h;
    let b = (x - x0) / h;
    a*y0 + b*y1 + ((a*a*a - a)*left + (b*b*b - b)*right)*h*h / 6.0
}
