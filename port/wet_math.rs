// PhotoCraft paint/src/render.rs: Wet Edges after coverage accumulation.
pub fn tone(v: f32) -> f32 {
    if v <= 0.5 {
        1.5 * v
    } else {
        let t = 2.0 * v - 1.0;
        0.75 - 0.16 * t * t
    }
}

pub fn gain(v: f32, t: f32) -> f32 {
    v * (0.5 + 0.5 * (t * t * (3.0 - 2.0 * t)))
}

// Dual Brush: the coverage of a round secondary tip shapes Linear Height.
pub fn height(v: f32, t: f32, root: f32) -> f32 {
    let doubled = if v > 0.5 { 1.0 } else { 2.0 * v };
    doubled - t * (1.0 - t) * root
}
