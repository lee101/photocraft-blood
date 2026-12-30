// PhotoCraft color/src/convert.rs: Bradford-adapted D50 display matrices.
pub fn red(x: f32, y: f32, z: f32) -> f32 {
    3.133856 * x - 1.616867 * y - 0.490615 * z
}

pub fn green(x: f32, y: f32, z: f32) -> f32 {
    1.916142 * y - 0.978768 * x + 0.033454 * z
}

pub fn blue(x: f32, y: f32, z: f32) -> f32 {
    0.071945 * x - 0.228991 * y + 1.405243 * z
}

pub fn x(r: f32, g: f32, b: f32) -> f32 {
    (0.436074 * r + 0.385064 * g + 0.143080 * b) / 0.96422
}

pub fn y(r: f32, g: f32, b: f32) -> f32 {
    0.222504 * r + 0.716878 * g + 0.060618 * b
}

pub fn z(r: f32, g: f32, b: f32) -> f32 {
    (0.013932 * r + 0.097104 * g + 0.714173 * b) / 0.82521
}

// PhotoCraft color/src/lab8.rs and engine-core/src/pixel_fill.rs.
pub fn nearest(level: u32) -> u32 {
    (level * 255 + 16384) / 32768
}

pub fn mix(old: f32, sample: f32, weight: f32) -> f32 {
    old * (1.0 - weight) + sample * weight
}

// PhotoCraft raster/src/lib.rs: decode normalized native planes before
// channel_cmds/refs.rs computes luminosity, without quantizing a composite.
pub fn lightness(l: f32) -> f32 {
    (l * 100.0 + 16.0) / 116.0
}

pub fn chroma(sample: f32) -> f32 {
    sample * 255.0 - 128.0
}
