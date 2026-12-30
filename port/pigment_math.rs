// PhotoCraft paint/src/dynamics.rs: random foreground/background mix and HSV purity.
pub fn background(base: f32, jitter: f32, random: f32) -> f32 {
    base + (1.0 - base) * jitter * random
}

pub fn purify(saturation: f32, purity: f32) -> f32 {
    if purity >= 0.0 { saturation + (1.0 - saturation) * purity } else { saturation * (1.0 + purity) }
}

// paint/src/render.rs: colour still changes when coverage has reached its ceiling.
pub fn weight(old: f32, ceiling: f32, value: f32) -> f32 {
    if old > 0.0 {
        let under = if ceiling > old { old / ceiling } else { 1.0 };
        let w = if ceiling > old { value } else { value * ceiling / old };
        w / (w + under * (1.0 - w))
    } else {
        1.0
    }
}

pub fn deposit(under: f32, color: f32, weight: f32, coverage: f32) -> f32 {
    (under + (color - under) * weight) * coverage
}
