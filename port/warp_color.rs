// PhotoCraft filters the premultiplied window and composites folds in f64.
pub fn tap(channel: f64, wx: f64, wy: f64) -> f64 {
    channel * wx * wy
}

pub fn over(top: f64, bottom: f64, keep: f64) -> f64 {
    top + bottom * keep
}
