// PhotoCraft algo/src/render.rs, Blinn-Phong shading in display RGB.
pub fn luminance(r: f32, g: f32, b: f32) -> f32 {
    0.299 * r + 0.587 * g + 0.114 * b
}

pub fn highlight(light: f32, base: f32, metal: f32) -> f32 {
    light * (1.0 - metal) + base * metal
}

pub fn output(base: f32, diffuse: f32, specular: f32, exposure: f32) -> f32 {
    (base * diffuse + specular) * exposure
}

pub fn gradient(lo: f32, hi: f32, scale: f32) -> f32 {
    (lo - hi) * 0.5 * scale
}
