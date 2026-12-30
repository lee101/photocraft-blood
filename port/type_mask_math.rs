// Alpha-only source over: Type Mask renders every text run opaque.
pub fn over(previous: f32, glyph: f32) -> f32 {
    glyph + previous * (1.0 - glyph)
}

pub fn byte_level(alpha: f32) -> f32 {
    alpha * 255.0 + 0.5
}
