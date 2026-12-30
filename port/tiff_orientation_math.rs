// Inverse of craft-libs image-codecs/src/orientation.rs walk: visit
// stored pixels in predictor order, writing directly to the upright raster.
pub fn origin(turn: u64, width: u64, height: u64, x: u64, y: u64) -> u64 {
    let u = if turn == 2 || turn == 3 || turn == 7 || turn == 8 { width - 1 - x } else { x };
    let v = if turn == 3 || turn == 4 || turn == 6 || turn == 7 { height - 1 - y } else { y };
    if turn >= 5 { u * height + v } else { v * width + u }
}

pub fn across(turn: u64, height: i64) -> i64 {
    let step = if turn >= 5 { height } else { 1 };
    if turn == 2 || turn == 3 || turn == 7 || turn == 8 { 0 - step } else { step }
}

pub fn down(turn: u64, width: i64) -> i64 {
    let step = if turn >= 5 { 1 } else { width };
    if turn == 3 || turn == 4 || turn == 6 || turn == 7 { 0 - step } else { step }
}
