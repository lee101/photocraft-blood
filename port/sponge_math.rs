// Scalar portions of PhotoCraft algo/retouch.rs, kept in f32 operation order.
pub fn grey(r: f32, g: f32, b: f32) -> f32 {
    0.299 * r + 0.587 * g + 0.114 * b
}

pub fn shadow(lo: f32, mid: f32, chroma: f32) -> f32 {
    let tail = if lo > 0.125 { lo - 0.125 } else { 0.0 };
    let raw = tail / 12.0 + (mid - lo) * 0.025;
    let cap = if raw < chroma / 6.0 { raw } else { chroma / 6.0 };
    if cap < lo { return cap; }
    lo
}

pub fn affine(change: f32, steps: f32) -> f32 {
    let second = (steps - 1.0) * (steps - 2.0) / 6.0;
    steps * (1.0 + change * (0.5 * (steps - 1.0) + change * second))
}

pub fn chroma(sample: f32, k: f32) -> f32 {
    ((sample * 255.0 - 128.0) * (1.0 - 0.2 * k) + 128.0) / 255.0
}
