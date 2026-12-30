// PhotoCraft crates/algo/src/stylize.rs: normalized relief and Sobel magnitude.
pub fn relief(near: f32, far: f32, scale: f32) -> f32 {
    0.5 + scale * (near - far)
}

pub fn band(a: i32, b: i32, c: i32) -> i32 {
    a + 2 * b + c
}

pub fn energy(gx: i32, gy: i32) -> i32 {
    gx * gx + gy * gy
}

// Expand each RGB high bit into a byte-wide mask, leaving alpha alone.
pub fn solar(pixel: u32) -> u32 {
    pixel ^ (((pixel >> 7) & 65793) * 255)
}
