// PhotoCraft compose/src/gradient_fill.rs: gradient handles in a mask frame.
pub fn centre(start: f64, size: f64, offset: f64) -> f64 {
    start + size / 2.0 + offset * size
}

pub fn offset(start: f64, size: f64, centre: f64) -> f64 {
    (centre - start - size / 2.0) / size
}

pub fn handle(centre: f64, direction: f64, reach: f64) -> f64 {
    centre + direction * reach
}

// PhotoCraft io/src/gradient_bake.rs: Hermite segment before the per-channel clamp.
pub fn spline(a: f64, b: f64, left: f64, right: f64, u: f64, smooth: f64) -> f64 {
    let square = u * u;
    let cube = square * u;
    let linear = a + (b - a) * u;
    let curve = (2.0 * cube - 3.0 * square + 1.0) * a
        + (cube - 2.0 * square + u) * left
        + (3.0 * square - 2.0 * cube) * b
        + (cube - square) * right;
    linear + (curve - linear) * smooth
}
