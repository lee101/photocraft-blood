// PhotoCraft clone_source::resample and retouch::over_native.
pub fn bilinear(a: f32, b: f32, c: f32, d: f32, x: f32, y: f32) -> f32 {
    let top = a + (b - a) * x;
    let bottom = c + (d - c) * x;
    top + (bottom - top) * y
}

pub fn over(dst: f32, src: f32, da: f32, sa: f32, oa: f32) -> f32 {
    (src * sa + dst * da * (1.0 - sa)) / oa
}
