// RGB8 arithmetic adapted from PhotoCraft algo/src/stylize2{.rs,/stagger.rs}.
pub fn share(a: f32, b: f32) -> f32 {
    0.55 + 0.085 * (a + b)
}

pub fn weight(distance: f32, length: f32) -> f32 {
    1.0 - distance / (length + 1.0)
}

pub fn streak(a: f32, b: f32, strength: f32) -> f32 {
    a + (b - a) * strength
}

pub fn soften(a: f32, b: f32) -> f32 {
    0.5 * (a + b)
}
