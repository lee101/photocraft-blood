pub fn diacritic(code: u32) -> bool {
    code >= 768 && code <= 879
}

pub fn anchor(base: f32, mark: f32, size: f32, units: f32) -> f32 {
    (base - mark) * (size / units)
}
