// Scale in document space around the translated text origin, after layout.
pub fn place(value: f64, origin: f64, factor: f64) -> f64 {
    origin + (value - origin) * factor
}

pub fn local(value: f64, origin: f64, factor: f64) -> f64 {
    origin + (value - origin) / factor
}
