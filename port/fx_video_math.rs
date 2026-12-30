// PhotoCraft crates/algo/src/video.rs. RGB8 output clamps negative
// numerators to zero, so signed truncation is sufficient here.
pub fn level(sum: i32, total: i32) -> i32 {
    (2 * sum + total) / (2 * total)
}

pub fn signal_i(r: f32, g: f32, b: f32) -> f32 {
    0.5959 * r - 0.2746 * g - 0.3213 * b
}

pub fn signal_q(r: f32, g: f32, b: f32) -> f32 {
    0.2115 * r - 0.5227 * g + 0.3112 * b
}
