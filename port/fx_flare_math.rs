// PhotoCraft algo/src/lens_flare.rs. Preserve the f32 order for ray coverage.
pub fn point(c: f32, axis: f32, normal: f32, unit: f32, t: f32, perp: f32) -> f32 {
    c + t * axis + perp * unit * normal
}

pub fn flood_growth(t: f32, before: f32, second: f32) -> f32 {
    second + (2.0 * t + 8.2 * t * t) * (second - before)
}

pub fn screen(color: f32, amount: f32) -> f32 {
    color + amount * (1.0 - color)
}

pub fn across(x: f32, y: f32, sin: f32, cos: f32, unit: f32, width: f32) -> f32 {
    (y * cos - x * sin) / unit / width
}
