// PhotoCraft vector/src/lib.rs: linear gradient sample and midpoint interpolation.
pub fn linear(along: f64, corner: f64, chord: f64) -> f64 {
    (along - corner) / chord + 0.5
}

pub fn remap(u: f64, midpoint: f64) -> f64 {
    if u <= midpoint { return 0.5 * u / midpoint; }
    0.5 + 0.5 * (u - midpoint) / (1.0 - midpoint)
}
