// PhotoCraft compose/src/effects/composite.rs and compose/src/psblend.rs:
// straight colour within the layer, followed by premultiplied coverage.
pub fn over(dst: f64, alpha: f64, src: f64, blended: f64, opacity: f64) -> f64 {
    dst * alpha * (1.0 - opacity) + opacity * (src * (1.0 - alpha) + blended * alpha)
}

pub fn coverage(back: f64, paint: f64, alpha: f64, weight: f64) -> f64 {
    back * (1.0 - alpha * weight) + paint * weight
}
