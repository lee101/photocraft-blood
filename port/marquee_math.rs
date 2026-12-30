// Normalized edge distance in photocraft-algo selection/marquee.rs.
pub fn coverage(radius: f64, across: f64) -> f64 {
    if across <= 0.0 {
        return 1.0;
    }
    0.5 - (radius - 1.0) * radius / across
}

// Unfeathered subtraction uses the complement of the shape's coverage.
pub fn subtract(old: u32, shape: u32) -> u32 {
    (old * (255 - shape) + 127) / 255
}
