// PhotoCraft paint/render/pencil_rim.rs::RimBand::covers, doubled octant offsets.
// The caller bounds the diameter to 5000 px before forming the products.
pub fn covers(a: u32, b: u32, limit: u32, flipped: bool) -> bool {
    (a * a + b * b <= limit) != flipped
}

// paint/dynamics.rs::grid_steps: use the major axis before snapping the minor one.
pub fn progress(cell: f64, start: f64, span: f64) -> f64 {
    (cell - start) / span
}
