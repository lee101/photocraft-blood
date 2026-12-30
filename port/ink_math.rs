// PhotoCraft compose/src/multichannel.rs and engine-core/src/cmd/multichannel_cmds.rs.
pub fn print(paper: f32, color: f32, solidity: f32, dot: f32) -> f32 {
    let keep = 1.0 - solidity * dot;
    keep * paper * (1.0 - dot + dot * color) + solidity * dot * color
}

pub fn fill(density: f32, coverage: f32, clip: f32) -> f32 {
    density + (1.0 - density) * (coverage * clip)
}

pub fn flatten(value: f32, alpha: f32) -> f32 {
    1.0 - (value * alpha + (1.0 - alpha))
}

// Opaque channel, normal source-over, or fade a completed tone blend.
pub fn mix(base: f32, paint: f32, amount: f32) -> f32 {
    (1.0 - amount) * base + amount * paint
}

pub fn screen(base: f32, paint: f32) -> f32 {
    base + paint - base * paint
}

pub fn exclusion(base: f32, paint: f32) -> f32 {
    base + paint - 2.0 * base * paint
}

// engine-core/src/pixel_fill.rs: alpha painting under existing coverage.
pub fn behind(base: f32, paint: f32, alpha: f32, under: f32) -> f32 {
    (base * alpha + paint * under) / (alpha + under)
}

// compose/src/psblend.rs: partial Fill changes the overlap, not just alpha.
pub fn overlap(base: f32, mixed: f32, paint: f32, a: f32, over: f32, alone: f32, out: f32) -> f32 {
    (a * (1.0 - over) / out) * base + (a * over / out) * mixed + ((1.0 - a) * alone / out) * paint
}

// color/src/blend.rs::composite_fill divides once, after the three contributions.
pub fn brush_overlap(base: f32, mixed: f32, paint: f32, a: f32, over: f32, alone: f32, out: f32) -> f32 {
    (a * (1.0 - over) * base + a * over * mixed + (1.0 - a) * alone * paint) / out
}

// paint/src/dynamics.rs: interpolate pose independently of the curved position.
pub fn pressure(start: f32, end: f32, fraction: f32) -> f32 {
    start + (end - start) * fraction
}

// paint/src/render.rs: a lighter dab never removes earlier coverage.
pub fn transfer(old: f32, value: f32, ceiling: f32) -> f32 {
    if ceiling > old { old + value * (ceiling - old) } else { old }
}
