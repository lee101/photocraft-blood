// Adapted from PhotoCraft compose/src/effects/paint.rs.
pub fn precise(d: f64, solid: f64, soft: f64, spread_ramp: bool) -> f64 {
    if !spread_ramp && d <= solid { return 1.0; }
    let v = 0.5 * (1.0 - (d - solid) / soft);
    if v < 0.0 { return 0.0; }
    if v > 1.0 { return 1.0; }
    v
}

pub fn outer_noise(v: f64, amount: f64, n: f64) -> f64 {
    let delta = amount * (2.0*n - 1.0);
    let slope = v * (1.0 / 0.24 - 1.0);
    if delta > 0.0 && slope < 1.0 { return v + delta*slope; }
    v + delta
}

pub fn inner_noise(v: f64, a: f64, n: f64) -> f64 {
    if v >= 0.95 { return v * (1.0 + (n - 0.5)*2.0*a); }
    if n < a*(1.0 - v)*(0.22 + 0.024/v) { return 0.0; }
    v * (1.0 + a*(2.0*n - v))
}
