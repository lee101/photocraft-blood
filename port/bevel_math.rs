// Adapted from PhotoCraft compose/src/effects/bevel.rs.
pub fn clamp_ratio(x: f64, span: f64) -> f64 {
    if span < 0.001 {
        if x >= 0.001 { return 1.0; }
        return x / 0.001;
    }
    if x >= span { return 1.0; }
    x / span
}

pub fn slope_dot(x: f64, y: f64, light_x: f64, light_y: f64, light_z: f64, length: f64) -> f64 {
    (x * light_x + y * light_y + light_z) / length
}
