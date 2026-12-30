// PhotoCraft paint/src/curve.rs: monotone cubic interval with limited tangents.
pub fn hermite(t: f32, span: f32, a: f32, b: f32, left: f32, right: f32) -> f32 {
    let t2 = t * t;
    let t3 = t * t * t;
    (2.0 * t3 - 3.0 * t2 + 1.0) * a + (t3 - 2.0 * t2 + t) * span * left
        + (3.0 * t2 - 2.0 * t3) * b + (t3 - t2) * span * right
}

// PhotoCraft paint/src/dynamics.rs: Transfer and Texture floor after jitter.
pub fn scalar(minimum: f32, control: f32, jitter: f32, random: f32) -> f32 {
    let value = (minimum + (1.0 - minimum) * control) * (1.0 - jitter * random);
    if value > minimum { value } else { minimum }
}

// paint/src/dynamics.rs applies scatter after size jitter, in tip radii.
pub fn spread(jitter: f32, control: f32, diameter: f32) -> f32 {
    let radius = if diameter > 1.0 { diameter / 2.0 } else { 0.5 };
    jitter * control * radius
}

pub fn signed(random: f32) -> f32 {
    random * 2.0 - 1.0
}
