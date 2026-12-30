// PhotoCraft effects/blur.rs and effects/paint.rs, with noise evaluated
// after the tent so the same document pixel has the same grain on each edit.
pub fn box_sample(sum: f64, left: f64, right: f64, end: f64, width: f64) -> f64 {
    (sum + end * (left + right)) / width
}

pub fn scatter(v: f64, amount: f64, n: f64) -> f64 {
    if v <= 0.0 { return 0.0; }
    if v >= 0.95 { return v * (1.0 + (n - 0.5) * 2.0 * amount); }
    if n < amount * (1.0 - v) * (0.22 + 0.024 / v) { return 0.0; }
    v * (1.0 + 2.0 * amount * n)
}
