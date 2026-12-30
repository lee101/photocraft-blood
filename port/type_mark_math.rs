pub fn inherited(start: u64, end: u64) -> u64 {
    if start == end && start > 0 { start - 1 } else { start }
}

pub fn units(code: u32) -> u64 {
    if code > 65535 { 2 } else { 1 }
}

pub fn face_slot(flags: u8) -> u8 {
    flags / 8
}

pub fn with_face(flags: u8, face: u8) -> u8 {
    flags % 8 + face * 8
}

pub fn tracking_step(base: i32, by: i32) -> i32 {
    if base + by < 0 - 1000 { 0 - 1000 } else if base + by > 10000 { 10000 } else { base + by }
}

pub fn leading_step(base: f64, by: f64) -> f64 {
    if base + by < 0.01 { 0.01 } else if base + by > 5000.0 { 5000.0 } else { base + by }
}
