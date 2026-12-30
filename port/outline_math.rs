// PhotoCraft crates/vector/src/stroke.rs and lib.rs: signed area and source-over.
pub fn cross(x: f64, y: f64, u: f64, v: f64) -> f64 {
    x * v - y * u
}

pub fn channel(src: f64, dst: f64, sa: f64, da: f64, alpha: f64) -> f64 {
    (src * sa + dst * da * (1.0 - sa)) / alpha
}

// PhotoCraft vector/src/align_edges.rs: preserve stroke reach on each side.
pub fn fit_scale(span: f64, target: f64, before: f64, after: f64) -> f64 {
    let fitted = target - before - after;
    if span > 1e-9 && fitted > 0.0 { return fitted / span; }
    1.0
}

pub fn fit_offset(start: f64, before: f64, lo: f64, scale: f64) -> f64 {
    start + before - lo * scale
}
