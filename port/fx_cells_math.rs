// PhotoCraft crates/algo/src/{fxutil,pixelate}.rs: seeded site geometry.
pub fn position(origin: f32, key: f32, cell: f32, jitter: f32) -> f32 {
    origin + (key + 0.1 + 0.8 * jitter) * cell
}

pub fn radius(cell: f32, noise: f32) -> f32 {
    cell * (0.45 + 0.35 * noise)
}

pub fn brightness(noise: f32) -> f32 {
    (noise - 0.5) * 0.08
}

pub fn grain(fine: f32, coarse: f32) -> f32 {
    0.5 * fine + 0.5 * coarse
}
