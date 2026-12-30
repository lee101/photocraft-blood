// PhotoCraft paint/src/retouch.rs: carry and blend in premultiplied space.
pub fn pickup(old: f32, sample: f32, alpha: f32, keep: f32) -> f32 {
    old * keep + (sample * alpha) * (1.0 - keep)
}

pub fn backdrop(smear: f32, blended: f32, alpha: f32) -> f32 {
    smear + (blended - smear) * alpha
}
