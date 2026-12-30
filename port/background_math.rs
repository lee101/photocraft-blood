// Adapted from PhotoCraft paint/bg_erase.rs, graded_weight and decontaminate.
pub fn weight(d: f32, tol: f32) -> f32 {
    if d <= 0.0 { return 1.0; }
    if d >= tol { return 0.0; }
    let plateau = if tol / 20.0 < 8.0 / 255.0 { tol / 20.0 } else { 8.0 / 255.0 };
    if d <= plateau { return 1.0; }
    1.0 - (d - plateau) / (tol - plateau)
}

pub fn clean(value: f32, sample: f32, keep: f32) -> f32 {
    let v = (value - sample * (1.0 - keep)) / keep;
    if v > 1.0 { return 1.0; }
    if v < 0.0 { return 0.0; }
    v
}
