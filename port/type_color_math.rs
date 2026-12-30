pub fn over(src: f32, old: f32, alpha: f32) -> f32 {
    src * alpha + old * (1.0 - alpha)
}

pub fn straight(premul: f32, alpha: f32) -> f32 {
    if alpha > 0.0 { premul / alpha } else { 0.0 }
}
