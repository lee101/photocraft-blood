// PhotoCraft vector_cmds/shape.rs and image_cmds.rs, pixel-space geometry.
pub fn line_scale(sx: f64, sy: f64, length: f64, transformed: f64) -> f64 {
    sx * sy * length / transformed
}

pub fn phase(offset: f64, scale: f64) -> f64 {
    offset * scale
}

pub fn tolerance(w: f64, h: f64) -> f64 {
    0.5 / w + 0.5 / h
}
