// Flow and relief arithmetic adapted from PhotoCraft crates/algo/src/oil.rs.
pub fn sigma(scale: f32, clean: f32) -> f32 {
    0.8 + scale * 0.6 + clean * 0.25
}

pub fn discriminant(e: f32, f: f32, g: f32) -> f32 {
    (e - g) * (e - g) + 4.0 * f * f
}

pub fn mixed(e: f32, g: f32, largest: f32) -> f32 {
    (e + g - largest + 0.0001) / (largest + 0.0001)
}

pub fn relief(mean: f32, texture: f32, detail: f32) -> f32 {
    mean * 4.0 + texture * (7.5 + 4.5 * (detail / 10.0))
}

pub fn length(style: f32) -> f32 {
    1.5 + style * 2.0
}
