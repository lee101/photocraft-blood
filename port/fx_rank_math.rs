// Adapted from PhotoCraft crates/algo/src/noise.rs (disc_rows, apply_threshold).
pub fn disc_limit(radius: i32, dy: i32) -> i32 {
    radius * radius + radius - dy * dy
}
pub fn within(old: f32, median: f32, tolerance: f32) -> bool {
    let delta = old / 255.0 - median / 255.0;
    delta <= tolerance && 0.0 - delta <= tolerance
}
