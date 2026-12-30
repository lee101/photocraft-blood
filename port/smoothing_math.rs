// PhotoCraft paint/src/dynamics.rs: smoother and speed-spacing interpolation.
pub fn advance(start: f64, target: f64, fraction: f64) -> f64 {
    start + (target - start) * fraction
}

pub fn string_pull(distance: f64, length: f64) -> f64 {
    (distance - length) / distance
}

pub fn speed_fraction(elapsed: f64, remainder: f64) -> f64 {
    (elapsed - remainder) / elapsed
}
