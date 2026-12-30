// Specialize PhotoCraft sharpen/exact.rs and resize_noise.rs for finite RGB8.
pub fn detail(original: f32, blurred: f32, amount: f32) -> f32 {
    original + amount * (original - blurred)
}

pub fn reduce(original: f64, total: f64, weight: f64, strength: f64) -> f64 {
    original * (1.0 - strength) + total / weight * strength
}

pub fn exponent(offset: f32, sigma: f32) -> f32 {
    (0.0 - offset * offset) / (2.0 * sigma * sigma)
}
