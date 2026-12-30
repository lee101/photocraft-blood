// PhotoCraft paint/src/dynamics.rs and render.rs.
pub fn stretch(scale: f32, tilt: f32) -> f32 {
    1.0 + scale * tilt / 90.0
}

pub fn projection(x: f32, y: f32, cosine: f32, sine: f32, factor: f32) -> f32 {
    (x * cosine - y * sine) * factor
}

pub fn lerp(a: f32, b: f32, f: f32) -> f32 {
    a + (b - a) * f
}
