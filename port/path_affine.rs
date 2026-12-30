// One output coordinate of PhotoCraft geom::Affine::apply and its centered translation.
pub fn coord(a: f64, c: f64, e: f64, x: f64, y: f64) -> f64 {
    a * x + c * y + e
}

pub fn offset(a: f64, c: f64, x: f64, y: f64, dest: f64) -> f64 {
    dest - (a * x + c * y)
}
