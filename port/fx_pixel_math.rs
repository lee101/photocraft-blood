// PhotoCraft crates/algo/src/pixelate.rs and fxutil.rs.
pub fn luma(r: f32, g: f32, b: f32) -> f32 {
    0.299 * r + 0.587 * g + 0.114 * b
}

pub fn variance(sum: f32, squares: f32) -> f32 {
    squares / 9.0 - (sum / 9.0) * (sum / 9.0)
}

pub fn large_dot(cell: f32, ink: f32, touch: f32, corner: f32) -> f32 {
    cell * (0.5 + (ink - touch) / (1.0 - touch) * (corner - 0.5))
}
