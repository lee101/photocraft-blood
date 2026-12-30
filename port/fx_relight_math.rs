// PhotoCraft algo/src/relight.rs. Keep the intermediate f32 rounding.
pub fn luma(r: f32, g: f32, b: f32) -> f32 {
    0.2126 * r + 0.7152 * g + 0.0722 * b
}

pub fn sigma(softness: f32, side: f32) -> f32 {
    softness / 100.0 * 0.08 * side
}

pub fn dot(x: f32, y: f32, z: f32, a: f32, b: f32, c: f32) -> f32 {
    x * a + y * b + z * c
}

pub fn channel(v: f32, illumination: f32, shade: f32, color: f32) -> f32 {
    (v / illumination) * shade * color
}
