// PhotoCraft algo/src/render.rs: preserve the f32 order at lattice boundaries.
pub fn ease(t: f32) -> f32 {
    t * t * (3.0 - 2.0 * t)
}

pub fn mix(a: f32, b: f32, t: f32) -> f32 {
    a + (b - a) * t
}

pub fn fiber_x(variance: f32) -> f32 {
    0.08 + variance / 64.0 * 0.6
}

pub fn fiber_y(x: f32, variance: f32, strength: f32) -> f32 {
    x / (2.0 + strength * 1.5) * (0.5 + variance / 32.0)
}

pub fn fiber_level(sum: f32, norm: f32, variance: f32, grain: f32) -> f32 {
    (sum / norm - 0.5) * (1.6 + variance / 40.0) + 0.5 + (grain - 0.5) * 0.25
}

pub fn cloud_level(d: f32, h: f32, root: f32) -> f32 {
    0.5 + 0.5 * 2.2 / h * d / root
}
