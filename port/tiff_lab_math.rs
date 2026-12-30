// craft-libs image-codecs TIFF convert_ab, 8-bit signed case.
// Applying the same sign-bit flip on import and export is its own inverse.
// Preserve the high alpha and L bytes; ICCLab is already biased.
pub fn signed_chroma(pixel: u32) -> u32 {
    pixel ^ 0x8080
}

// io/src/tiff_layers.rs matte_and_drop_alpha: Lab paper is (255,128,128).
pub fn paper(sample: u32, alpha: u32, white: u32) -> u32 {
    (sample * alpha + white * (255 - alpha) + 127) / 255
}

pub fn flatten(pixel: u32) -> u32 {
    let alpha = pixel >> 24;
    let l = paper((pixel >> 16) & 255, alpha, 255);
    let a = paper((pixel >> 8) & 255, alpha, 128);
    let b = paper(pixel & 255, alpha, 128);
    (255 << 24) | (l << 16) | (a << 8) | b
}
