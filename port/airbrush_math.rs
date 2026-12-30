// PhotoCraft paint/src/dynamics.rs: airbrush interval and interpolation.
pub fn interval(rate: f64) -> f64 {
    1000.0 / rate
}

pub fn fraction(duration: f64, remainder: f64) -> f64 {
    let f = (duration - remainder) / duration;
    if f < 0.0 { 0.0 } else if f > 1.0 { 1.0 } else { f }
}

// PhotoCraft paint/src/lib.rs: 8-bit Eraser build-up shoulder at zero hardness.
pub fn shoulder(radius: f32, minimum: f32) -> f32 {
    let width = 0.75 * radius;
    if width > minimum { width } else { minimum }
}
