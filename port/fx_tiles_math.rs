// From PhotoCraft crates/algo/src/stylize2.rs: keep the f32 operation order.
pub fn shift(random: f32, limit: f32) -> f32 {
    (random * 2.0 - 1.0) * limit
}

pub fn local(pixel: f32, offset: f32, origin: f32) -> f32 {
    pixel + 0.5 - offset - origin
}

pub fn sample(pixel: f32, offset: f32) -> f32 {
    pixel + 0.5 - offset
}
