// PhotoCraft compose/src/pattern.rs: pixel footprint and inverse placement.
pub fn tap(pos: f64, index: f64, count: f64, origin: f64) -> f64 {
    pos + (index + 0.5) / count - origin
}

pub fn tile_u(x: f64, y: f64, cs: f64, sn: f64, inv: f64) -> f64 {
    (x * cs - y * sn) * inv - 0.5
}

pub fn tile_v(x: f64, y: f64, cs: f64, sn: f64, inv: f64) -> f64 {
    (x * sn + y * cs) * inv - 0.5
}

// PhotoCraft compose/src/pattern.rs: the unlinked magnified overlay samples
// integer document indices rather than the centres used by Pattern Fill.
pub fn overlay_origin(rounded: f64, inv: f64) -> f64 {
    rounded - 0.5 * (1.0 / inv - 1.0)
}
