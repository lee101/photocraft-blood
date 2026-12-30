// PhotoCraft image_cmds.rs: resolve unrounded pixels at the document's input DPI.
pub fn points(value: f64, dpi: f64) -> f64 {
    value * (dpi / 72.0)
}

pub fn print_pixels(pixels: f64, target: f64, current: f64) -> f64 {
    pixels * target / current
}
