pub fn elevate(anchor: f64, control: f64) -> f64 {
    anchor + 2.0 / 3.0 * (control - anchor)
}

pub fn area_term(x: f64, y: f64, next_x: f64, next_y: f64) -> f64 {
    x * next_y - next_x * y
}
