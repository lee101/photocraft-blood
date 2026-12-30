// Scalar kernels from PhotoCraft algo/retouch.rs and engine-paint retouch_cmds/dab.rs.
pub fn detail(value: f32, blurred: f32) -> f32 {
    let limit = 6.0 / 255.0;
    let delta = value - blurred;
    let distance = if delta < 0.0 { 0.0 - delta } else { delta };
    value + delta * limit / (limit + distance)
}

pub fn sharpen(value: f32, sum: f32, weight: f32) -> f32 {
    if weight > 0.000001 { return value + 0.5 * (value - sum / weight); }
    value
}

pub fn share(distance: f32, radius: f32) -> f32 {
    let r = if radius < 0.5 { 0.5 } else { radius };
    let amount = distance / (2.0 * r * 0.25);
    if amount > 1.0 { return 1.0; }
    amount
}
