// RGB8 specialization of craft-libs image-codecs/src/codecs/tiff/encode.rs Level::row.
// Sums are exact integers; half ties round up as for Rust f64::round on nonnegative samples.
pub fn average(total: u32, weight: u32) -> u32 {
    if weight == 0 { 0 } else { (total + weight / 2) / weight }
}

pub fn downsample(red: u32, green: u32, blue: u32, weight: u32, count: u32) -> u32 {
    (average(weight, count) << 24) | (average(red, weight) << 16)
        | (average(green, weight) << 8) | average(blue, weight)
}
