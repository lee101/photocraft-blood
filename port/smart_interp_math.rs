// PhotoCraft transform.rs: edge coverage at a pixel centre and bilinear taps.
pub fn coverage(distance: f64, footprint: f64) -> f64 {
    distance / footprint + 0.5
}

pub fn add(sum: f64, value: f64, x: f64, y: f64) -> f64 {
    sum + value * x * y
}
