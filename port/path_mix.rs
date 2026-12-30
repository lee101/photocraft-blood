// PhotoCraft compose/src/psblend.rs::composite projected onto one RGB8 channel.
pub fn channel(base: f64, source: f64, blended: f64, ab: f64, alpha: f64, out: f64) -> f64 {
    ((1.0 - alpha) * ab * base + (1.0 - ab) * alpha * source + alpha * ab * blended) / out
}
