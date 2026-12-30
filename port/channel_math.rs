// PhotoCraft engine-core channel_cmds/selection.rs: combine channel strengths.
pub fn add(a: f32, b: f32) -> f32 {
    a + b - a * b
}

pub fn subtract(a: f32, b: f32) -> f32 {
    a * (1.0 - b)
}

pub fn intersect(a: f32, b: f32) -> f32 {
    a * b
}

// PhotoCraft engine-paint fill_cmds.rs: 8-bit RGB Quick Mask fill.
pub fn quick_gray(r: u32, g: u32, b: u32) -> u32 {
    (30 * r + 59 * g + 11 * b + 50) / 100
}

// Preserve the order of over_native and dither8 before 8-bit quantization.
pub fn stroke(old: f32, tone: f32, amount: f32, noise: f32) -> f32 {
    let value = old + (tone - old) * amount;
    value + (noise - 0.5) / 255.0
}

// PhotoCraft engine-core channel_cmds/spot.rs: print into the flattened image.
pub fn merge(base: f32, ink: f32, solidity: f32, density: f32) -> f32 {
    let over = solidity * ink + (1.0 - solidity) * base * ink;
    base + (over - base) * density
}

// Gray8 plane to the editor's opaque ARGB preview. Input is a byte.
pub fn gray_pixel(level: u32) -> u32 {
    4278190080 + level * 65793
}
