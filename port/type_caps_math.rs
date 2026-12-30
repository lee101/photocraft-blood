pub fn upper_ascii(code: u32) -> u32 {
    if code >= 97 && code <= 122 { code - 32 } else { code }
}

pub fn scaled(size: f32, caps: u8, lower: bool) -> f32 {
    if caps == 1 && lower { size * 0.7 } else { size }
}
