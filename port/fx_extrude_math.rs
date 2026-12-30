// RGB geometry and lighting from PhotoCraft algo/src/stylize2.rs.
pub fn level(r: f32, g: f32, b: f32) -> f32 {
    (r + g + b) / 3.0
}

pub fn offset(depth: f32, height: f32, diagonal: f32) -> f32 {
    depth * 0.25 * height / diagonal
}

pub fn peak(height: f32, depth: f32, side: f32) -> f32 {
    height * depth / 255.0 * side
}

pub fn light(normal: f32, half: f32, norm: f32) -> f32 {
    (half * 0.70710677 - normal * 0.5) / norm
}
