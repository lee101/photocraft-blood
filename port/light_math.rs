// craft-develop image_tone: keep the reference's f32 operation order.
pub fn luma(r: f32, g: f32, b: f32) -> f32 {
    0.2126 * r + 0.7152 * g + 0.0722 * b
}

pub fn hue(x: f32, low: f32, high: f32, a: f32, b: f32) -> f32 {
    a + (b - a) * (x - low) / (high - low)
}

pub fn mix(a: f32, b: f32, t: f32) -> f32 {
    a + (b - a) * t
}

pub fn local(a: f32, b: f32, t: f32) -> f32 {
    a * (1.0 - t) + b * t
}

pub fn guided(u: f32, d: f32, ud: f32, uu: f32) -> f32 {
    (ud - u * d) / (uu - u * u + 0.01)
}

pub fn white(a: f32, b: f32, c: f32, d: f32, near: f32, m: f32) -> f32 {
    a + b * near + c * near * near + d * m / 10.0
}
