// PhotoCraft crates/algo/src/other2.rs: RGB8 Custom and HSB/HSL.
pub fn divided(sum: i64, scale: i64, factor: i64, bits: i64, offset: i64) -> i64 {
    (((sum + scale / 2) * factor) >> bits) + offset
}

pub fn channel(sum: f32, scale: f32, offset: f32) -> f32 {
    sum / scale + offset / 255.0
}

pub fn lightness(high: f32, low: f32) -> f32 {
    (high + low) / 2.0
}

pub fn secondary(chroma: f32, distance: f32) -> f32 {
    chroma * (1.0 - distance)
}
