// PhotoCraft paint/src/dynamics.rs::grid_steps and lerp_pt, one axis at a time.
pub fn minor(start: f64, delta: f64, major: f64, span: f64, cell: f64) -> f64 {
    start + delta * ((cell - major) / span)
}

pub fn along(start: f64, end: f64, t: f64) -> f64 {
    start + (end - start) * t
}
