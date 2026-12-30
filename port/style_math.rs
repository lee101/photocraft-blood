// PhotoCraft image_cmds.rs uses the mean of the rounded canvas scale factors.
pub fn resize_factor(horizontal: f64, vertical: f64) -> f64 {
    (horizontal + vertical) / 2.0
}

pub fn reference(value: f64, scale: f64, translation: f64) -> f64 {
    value * scale + translation
}

pub fn half_up(value: f64, percent: f64) -> f64 {
    value * percent / 100.0 + 0.5
}
