// PhotoCraft algo/retouch.rs and engine-paint retouch_cmds/dab.rs.
pub fn shadow_burn(v: f32, below: f32, b: f32) -> f32 {
    let result = v - below * b / (2.0 - b);
    if result < 0.0 { return 0.0; }
    result
}

pub fn middle(v: f32, raised: f32) -> f32 {
    let weight = 4.0 * v * (1.0 - v);
    v + weight * (raised - v)
}

pub fn build_share(step: f32, add: f32, before: f32, group: f32) -> f32 {
    if before <= 0.0 { return step * add; }
    let left = 1.0 - step * before;
    let safe = if left < 0.000001 { 0.000001 } else { left };
    step * (group - before) / safe
}

pub fn smooth(value: f32, lo: f32, hi: f32) -> f32 {
    let t = (value - lo) / (hi - lo);
    if t <= 0.0 { return 0.0; }
    if t >= 1.0 { return 1.0; }
    t * t * (3.0 - 2.0 * t)
}
