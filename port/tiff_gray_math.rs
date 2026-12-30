// Expand an MSB-first unsigned grayscale sample (1, 2, 4 or 8 bits)
// to the byte range. WhiteIsZero reverses luminance, not transparency.
pub fn level(byte: u32, shift: u32, mask: u32, white_zero: bool) -> u32 {
    let raw = (byte >> shift) & mask;
    let gray = if white_zero { mask - raw } else { raw };
    gray * (255 / mask)
}

// PhotoCraft paint/src/retouch.rs over_native, one gray and one alpha sample.
pub fn over(old: f32, tone: f32, alpha: f32, amount: f32, out: f32) -> f32 {
    (tone * amount + old * alpha * (1.0 - amount)) / out
}
