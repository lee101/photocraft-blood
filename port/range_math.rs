// D50-adapted sRGB matrix from PhotoCraft's built-in craft-cms profile.
// Retain ICC fixed-point precision until the XYZ stage output.
pub fn x(r: f64, g: f64, b: f64) -> f64 {
    0.43603515625*r + 0.3851165771484375*g + 0.1430511474609375*b
}

pub fn y(r: f64, g: f64, b: f64) -> f64 {
    0.2224884033203125*r + 0.7169036865234375*g + 0.06060791015625*b
}

pub fn z(r: f64, g: f64, b: f64) -> f64 {
    0.013916015625*r + 0.0970611572265625*g + 0.71392822265625*b
}
