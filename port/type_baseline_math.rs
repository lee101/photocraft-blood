pub fn drawn_size(size: f32, baseline: u8) -> f32 {
    if baseline == 0 { size } else { size * 0.583 }
}

pub fn shift(size: f32, baseline: u8, offset: f32) -> f32 {
    if baseline == 1 {
        offset + size * 0.333
    } else if baseline == 2 {
        offset - size * 0.333
    } else {
        offset
    }
}

pub fn step(offset: f32, by: f32) -> f32 {
    if offset + by < 0.0 - 5000.0 {
        0.0 - 5000.0
    } else if offset + by > 5000.0 {
        5000.0
    } else {
        offset + by
    }
}

pub fn scale(percent: f32) -> f32 {
    if percent <= 0.0 { 0.0 } else if percent < 1.0 { 0.01 } else { percent / 100.0 }
}
