// Trilinear interpolation of craft-cms RGBA8 texels. At an 8-bit
// coordinate each fractional weight has denominator 255.
pub fn mix(a: u32, b: u32, t: u32) -> u32 {
    a * (255 - t) + b * t
}

pub fn level(weighted: u32) -> u32 {
    (weighted + 8290687) / 16581375
}
