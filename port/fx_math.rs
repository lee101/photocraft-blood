// PhotoCraft smart_cmds/rendering.rs and color/blend.rs.
pub fn coverage(a: f32, b: f32, weight: f32) -> f32 {
    a + (b - a) * weight
}

pub fn mix(base: f32, blend: f32, a: f32, b: f32, weight: f32) -> f32 {
    base * a * (1.0 - weight) + blend * b * weight
}

pub fn over(base: f32, top: f32, blend: f32, a: f32, b: f32) -> f32 {
    (1.0 - b) * a * base + (1.0 - a) * b * top + b * a * blend
}

pub fn slide(sum: f32, add: f32, remove: f32) -> f32 {
    sum + (add - remove)
}
