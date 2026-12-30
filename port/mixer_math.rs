// Scalar kernels from PhotoCraft crates/paint/src/mixer.rs and retouch.rs.
pub fn pickup_weight(w: f32) -> f32 {
    let square = w * w;
    square * (square * square)
}

pub fn pickup_log(wet: f32, mix: f32) -> f32 {
    0.0 - 1.3 + 0.85 * mix - 1.26 * wet
}

pub fn load_share(mixed: f32, power: f32) -> f32 {
    1.0 - mixed * (1.0 - 0.39 * power)
}

pub fn over(dst: f32, alpha: f32, src: f32, cover: f32, out_alpha: f32) -> f32 {
    (src * cover + dst * alpha * (1.0 - cover)) / out_alpha
}

pub fn selected(dst: f32, alpha: f32, src: f32, sa: f32, k: f32, out_alpha: f32) -> f32 {
    if out_alpha > 0.0 {
        (dst * alpha * (1.0 - k) + src * sa * k) / out_alpha
    } else {
        dst * (1.0 - k) + src * k
    }
}

pub fn accumulate(sum: f32, value: f32, weight: f32, alpha: f32) -> f32 {
    sum + value * weight * alpha
}

pub fn carry(old: f32, sample: f32, step: f32) -> f32 {
    old + (sample - old) * step
}
