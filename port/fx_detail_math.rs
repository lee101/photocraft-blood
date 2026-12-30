// PhotoCraft algo/src/{blur,sharpen}.rs and sharpen/exact.rs.
pub fn offset(axis: f32, distance: f32, i: f32, steps: f32) -> f32 {
    axis * distance * (i / steps - 0.5)
}

pub fn tap(x: f32, y: f32, norm: f32) -> f32 {
    x * y * norm
}

pub fn high(original: f32, blurred: f32) -> f32 {
    0.5 + (original - blurred)
}

pub fn thresholded(original: f32, diff: f32, magnitude: f32, gain: f32, threshold: f32) -> f32 {
    if magnitude + 0.000001 >= threshold { original + gain * diff } else { original }
}

pub fn smart(original: f32, diff: f32, gain: f32, noise: f32, attenuation: f32) -> f32 {
    original + gain * diff * (1.0 - noise * attenuation)
}
