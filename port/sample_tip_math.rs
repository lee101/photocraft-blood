// PhotoCraft paint/src/{tile,reduced_tip}.rs: preserve f32 evaluation order.
pub fn interpolate(a: f32, b: f32, c: f32, d: f32, x: f32, y: f32) -> f32 {
    let top = a + (b - a) * x;
    let bottom = c + (d - c) * x;
    top + (bottom - top) * y
}

pub fn tent(a: f32, b: f32, c: f32) -> f32 {
    (a + 2.0 * b + c) * 0.25
}
