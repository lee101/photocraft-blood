// PhotoCraft io/src/abr_map.rs: fit and quantization after box filtering.
pub fn ratio(edge: f32) -> f32 {
    if edge > 2500.0 { edge / 2500.0 } else { 1.0 }
}

pub fn density(sum: f32, count: f32) -> f32 {
    (sum / count) * 65535.0 + 0.5
}

pub fn spacing(percent: f32) -> f32 {
    if percent == 0.0 { 0.25 } else if percent > 1000.0 { 10.0 } else { percent / 100.0 }
}

pub fn percent(value: f64) -> f64 {
    value / 100.0
}

pub fn tilt(value: f64) -> f64 {
    value * 0.9
}

// PhotoCraft io/src/abr_map.rs: pattern_tile and fitted texture scale.
pub fn luma(red: f32, green: f32, blue: f32) -> f32 {
    0.299 * red + 0.587 * green + 0.114 * blue
}

pub fn texture_ratio(edge: f32) -> f32 {
    if edge > 1024.0 { edge / 1024.0 } else { 1.0 }
}

pub fn texture_scale(scale: f32, reduction: f32) -> f32 {
    let result = scale * reduction;
    if result > 10.0 { 10.0 } else { result }
}

pub fn strength(minimum: f32, end: f32) -> f32 {
    minimum + (1.0 - minimum) * end
}

pub fn exported_percent(value: f64) -> f64 {
    value * 100.0
}
