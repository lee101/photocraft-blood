// PhotoCraft paint/src/render.rs::block_square. Round each edge separately.
pub fn lower(v: f64, edge: f64) -> f64 {
    v - edge * 7.0 / 16.0
}

pub fn upper(v: f64, edge: f64) -> f64 {
    v + edge * 9.0 / 16.0
}
