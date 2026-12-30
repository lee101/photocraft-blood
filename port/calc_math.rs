// PhotoCraft engine-core channel_cmds/calc.rs and refs.rs.
// Preserve the floating-point operation order of the two commands.
pub fn mix(base: f32, applied: f32, weight: f32) -> f32 {
    base + (applied - base) * weight
}

pub fn masked(base: f32, applied: f32, opacity: f32, mask: f32) -> f32 {
    base + (applied - base) * opacity * mask
}

pub fn alpha(base: f32, weight: f32) -> f32 {
    weight + base * (1.0 - weight)
}

pub fn over(base: f32, top: f32, mixed: f32, a: f32, weight: f32, out: f32) -> f32 {
    let blended = top + (mixed - top) * a;
    (weight * blended + a * (1.0 - weight) * base) / out
}

pub fn scaled(base: f32, delta: f32, scale: f32, offset: f32) -> f32 {
    (base + delta) / scale + offset
}

pub fn lum(r: f32, g: f32, b: f32) -> f32 {
    0.3 * r + 0.59 * g + 0.11 * b
}

pub fn soft(base: f32, top: f32) -> f32 {
    2.0 * base * top + base * base * (1.0 - 2.0 * top)
}

pub fn curve(b: f32) -> f32 {
    ((16.0 * b - 12.0) * b + 4.0) * b
}

// channel_cmds/planes.rs::tone and calc.rs::apply_image. Do not
// cancel successive inversions at half-byte rounding boundaries.
pub fn tone(ink: f32) -> f32 {
    1.0 - ink
}

pub fn plate_mix(base: f32, applied: f32, weight: f32) -> f32 {
    1.0 - (base + (applied - base) * weight)
}
