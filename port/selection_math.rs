// Adapted from PhotoCraft algo/src/selection/morphology.rs.
// Return a GRAY8 level. The caller rounds the step size once per mask.
pub fn measured(distance: f64, width: f64, step: f64, single: bool) -> f64 {
    let offset = distance - 1.0;
    if single {
        if distance >= width { return 0.0; }
        return 255.0 - distance * step;
    }
    if offset >= width { return 0.0; }
    255.0 - offset * step
}

pub fn border(distance: f64, radius: f64) -> f64 {
    255.0 * (1.0 - (distance - 1.0) / radius)
}
