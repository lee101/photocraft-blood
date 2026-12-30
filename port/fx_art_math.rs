// Adapted from PhotoCraft algo/src/artistic_fx.rs, Chrome and Halftone Pattern.
pub fn wave(luma: f32, detail: f32, edge: f32, pi: f32) -> f32 {
    (luma * (2.5 + detail / 10.0 * 3.0) + edge * 6.0) * 2.0 * pi
}

pub fn hermite(t: f32) -> f32 {
    t * t * (3.0 - 2.0 * t)
}

pub fn gradient(a: f32, b: f32, c: f32, d: f32, e: f32, f: f32) -> f32 {
    ((a + 2.0 * b + c) - (d + 2.0 * e + f)) / 8.0
}

pub fn cover(lo: f32, hi: f32, tau: f32, gain: f32) -> f32 {
    if hi > lo {
        lo + ((0.5 + tau * gain) * (hi - lo) - 0.5 * gain * (hi * hi - lo * lo))
    } else {
        lo
    }
}

pub fn ink(lo: f32, hi: f32, t: f32, spot: f32, gain: f32) -> f32 {
    0.5 + (lo + (hi - lo) * t - spot) * gain
}
