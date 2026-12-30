// PhotoCraft vector/src/shapes.rs: adjacent corner scaling and line normal.
pub fn scale(side: f64, a: f64, b: f64) -> f64 {
    if a + b > side && a + b > 0.0 { return side / (a + b); }
    1.0
}

pub fn normal(delta: f64, length: f64, weight: f64) -> f64 {
    delta / length * (weight / 2.0)
}

pub fn vertex(center: f64, radius: f64, ratio: f64, axis: f64) -> f64 {
    center + radius * ratio * axis
}

// Intersection of the shaft edge with the bent rear edge of an arrowhead.
pub fn reach(size: f64, notch: f64, weight: f64, width: f64) -> f64 {
    if weight >= width { return size; }
    size * (1.0 - notch * (1.0 - weight / width))
}
