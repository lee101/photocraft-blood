// PhotoCraft paint/src/render.rs and dynamics.rs: geometric rim and angular jitter.
pub fn rim(radius: f32, distance: f32, gradient: f32) -> f32 {
    if gradient > 0.0 {
        0.5 + (radius - distance) * distance / gradient
    } else {
        1.0
    }
}

pub fn rotate(angle: f32, control: f32, signed: f32, jitter: f32) -> f32 {
    angle + (control + signed * jitter * 180.0)
}
