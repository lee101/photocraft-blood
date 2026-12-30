pub fn sample(row: f32) -> f32 {
    1.25 * (row + 0.5) / 48.0 - 0.25
}

pub fn quad(a: f32, b: f32, c: f32, t: f32) -> f32 {
    let u = 1.0 - t;
    u * u * a + 2.0 * u * t * b + t * t * c
}

pub fn adjustment(gap: f32, excess: f32, base: f32, depth: f32) -> f32 {
    let near = if gap < 0.1 { gap } else { 0.1 };
    let origin = if base < 0.1 { base } else { 0.1 };
    let k = (0.0 - 0.0033 + 0.5384 * (base - gap) + 0.5526 * (depth - excess) - 0.1612 * (origin - near)) * 1000.0;
    if k < 0.0 - 400.0 { 0.0 - 400.0 } else if k > 400.0 { 400.0 } else { k }
}
