// PhotoCraft crates/algo/src/blur.rs and blur/radial.rs, kernel arithmetic.
pub fn zoom(span: f32, index: f32, intervals: f32) -> f32 {
    1.0 - span * index / intervals
}
pub fn spin(arc: f32, index: f32, intervals: f32) -> f32 {
    (index / intervals - 0.5) * arc
}
pub fn surface_weight(delta: f32, width: f32) -> f32 {
    if delta < width { 1.0 - delta / width } else { 0.0 }
}

// PhotoCraft blur2::smart_blur, average::apply_policy and other2::blur_kernel_u8.
pub fn neighbour(mix: f32) -> f32 {
    mix / (9.0 - 8.0 * mix)
}
pub fn fade(original: f32, mean: f32, coverage: f32) -> f32 {
    original + (mean - original) * coverage
}
pub fn weighted(color: u32, alpha: u32) -> u32 {
    (color * alpha + 127) / 255
}
pub fn eighths(sum: u32) -> u32 {
    (sum + 4) / 8
}

// blur.rs::boxes_for_gauss at n = 3. Keep f32 evaluation order.
pub fn ideal_squared(sigma: f32) -> f32 {
    12.0 * sigma * sigma / 3.0 + 1.0
}
pub fn lower_count(sigma: f32, width: f32) -> f32 {
    (12.0 * sigma * sigma - 3.0 * (width * width) - 12.0 * width - 9.0) / (0.0 - 4.0 * width - 4.0)
}

// PhotoCraft blur2.rs::shape_inside, normalized coordinates.
pub fn heart(u: f32, v: f32) -> bool {
    let x = u * 1.2;
    let y = 0.15 - v * 1.2;
    let d = x * x + y * y - 1.0;
    d * d * d - x * x * y * y * y <= 0.0
}
pub fn crossing(u: f32, v: f32, xi: f32, yi: f32, xj: f32, yj: f32) -> bool {
    u < (xj - xi) * (v - yi) / (yj - yi) + xi
}

// blur2.rs::lens_blur, iris boundary and specular highlight rolloff.
pub fn iris(edge: f32, curvature: f32) -> f32 {
    edge + (1.0 - edge) * curvature
}
pub fn highlight(boost: f32, t: f32) -> f32 {
    1.0 + boost * (t * t * (3.0 - 2.0 * t))
}

// PhotoCraft gallery.rs: smooth focus falloff and two-pin Field projection.
pub fn smooth(t: f32) -> f32 {
    t * t * (3.0 - 2.0 * t)
}
pub fn along(x: f32, y: f32, dx: f32, dy: f32) -> f32 {
    (x * dx + y * dy) / (dx * dx + dy * dy)
}
pub fn field_weight(x: f32, y: f32) -> f32 {
    1.0 / (x * x + y * y + 1.0)
}

// PhotoCraft gallery/streak.rs: projected streak extent and integrated taper.
pub fn streak_half(len: f32) -> f32 {
    (len + 0.5) / 2.0
}
pub fn streak_fade(taper: f32, len: f32) -> f32 {
    12.0 * taper / len
}
pub fn projection(x: f32, y: f32, sx: f32, sy: f32, squared: f32) -> f32 {
    (x * sx + y * sy) / squared
}

// gallery/spin_plan.rs: midpoint of an angular sampling interval.
pub fn spin_midpoint(theta: f32, index: f32, count: f32) -> f32 {
    theta * ((index + 0.5) / count - 0.5)
}
