// PhotoCraft algo/src/poisson.rs and color/src/blend.rs.
pub fn relax(value: f32, sum: f32, count: f32, omega: f32) -> f32 {
    omega * (sum / count - value)
}

pub fn neighbors(left: f32, right: f32, up: f32, down: f32) -> f32 {
    left + right + up + down
}

pub fn correction(dst: f32, src: f32) -> f32 {
    dst - src
}
