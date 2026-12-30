pub fn coverage_power(mode: i32) -> f64 {
    if mode == 2 {
        0.55
    } else if mode == 1 {
        1.35
    } else {
        2.2
    }
}

pub fn engine_mode(mode: i32, platform: i32) -> i32 {
    if mode < 5 {
        mode
    } else if platform >= 5 && platform <= 255 {
        platform
    } else {
        3
    }
}
