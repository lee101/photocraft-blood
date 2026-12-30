// PhotoCraft compose/src/cmyk.rs normal and composite_ink, gamma 1.

// CMYK8 storage outside the canvas: four packed plates and a separate alpha byte.
pub fn extent_words(samples: u64) -> u64 {
    samples + (samples + 3) / 4
}

pub fn normal(base: f32, ink: f32, remaining: f32, coverage: f32, inv: f32) -> f32 {
    (remaining * base + coverage * ink) * inv
}

pub fn blend(base: f32, ink: f32, mixed: f32, wb: f32, ws: f32, both: f32) -> f32 {
    wb * base + ws * ink + both * mixed
}

pub fn matted(ink: f32, alpha: f32) -> f32 {
    1.0 - ink * alpha
}

// LayerMask::values_into and vector/src/feather.rs::blur_line.
pub fn density(raw: f32, amount: f32) -> f32 {
    1.0 - amount * (1.0 - raw)
}

pub fn filtered(acc: f32, below: f32, above: f32, end: f32, n: f32) -> f32 {
    (acc + end * (below + above)) / n
}

// compose/src/cmyk.rs::composite_ink_fill, gamma 1.
pub fn fill_ink(base: f32, mixed: f32, top: f32, wb: f32, both: f32, ws: f32) -> f32 {
    1.0 - (wb * base + both * mixed + ws * top)
}

// compose/src/psblend.rs::composite for a colour-mixing stack.
pub fn display_mix(base: f32, top: f32, mixed: f32, a: f32, w: f32, out: f32) -> f32 {
    ((1.0 - w) * a * base + (1.0 - a) * w * top + w * a * mixed) / out
}

// compose/src/advanced.rs::mix for an individually clipped layer.
pub fn clipped(base: f32, top: f32, a: f32, b: f32, coverage: f32, out: f32) -> f32 {
    (base * a + (top * b - base * a) * coverage) / out
}

// compose/src/cmyk.rs::composite_layer, premultiplied pass-through mix.
pub fn group_mix(before: f32, after: f32, wa: f32, wb: f32, alpha: f32) -> f32 {
    (before * wa + after * wb) / alpha
}

// compose/src/adjust/tone.rs::posterize on rounded 8-bit brightness.
pub fn posterize(x: u32, levels: u32) -> u32 {
    ((x * levels) / 256) * 255 / (levels - 1)
}

pub fn adjusted(base: f32, blended: f32, amount: f32) -> f32 {
    base + (blended - base) * amount
}

// compose/src/adjust/tone.rs and cmyk.rs interpolate the same 4096 samples.
pub fn lookup(left: f32, right: f32, fraction: f32) -> f32 {
    left * (1.0 - fraction) + right * fraction
}

pub fn toe(linear: f32, input: f32, bend: f32, raised: f32) -> f32 {
    linear * input - bend * raised
}

// compose/src/adjust/channels.rs::threshold_white, RGB8 rounded samples.
pub fn threshold(red: u32, green: u32, blue: u32, level: u32) -> bool {
    4915 * red + 9667 * green + 1802 * blue + 8192 >= 16384 * level
}

pub fn rgb_matte(sample: f32, alpha: f32) -> f32 {
    sample * alpha + (1.0 - alpha)
}

// Linear light, before the gamma correction and fitted shadow toe.
pub fn exposure_linear(decoded: f32, gain: f32, offset: f32) -> f32 {
    decoded * gain + offset
}

pub fn mixer(a: f32, b: f32, c: f32, d: f32, x: f32, y: f32, z: f32, k: f32, bias: f32) -> f32 {
    a * x + b * y + c * z + d * k + bias
}

// Color Balance: join the finite shadow slope to the power curve.
pub fn balance_join(t: f32, end: f32, slope: f32, value: f32, derivative: f32) -> f32 {
    let square = t * t;
    let cube = square * t;
    (cube - 2.0 * square + t) * end * slope + (3.0 * square - 2.0 * cube) * value
        + (cube - square) * end * derivative
}

pub fn selective_shift(ink: f32, black: f32) -> f32 {
    ink + black + ink * black
}

pub fn selective_accumulate(delta: f32, shift: f32, weight: f32) -> f32 {
    delta + shift * weight
}

pub fn photo_dot(x: f32, y: f32, z: f32, r: f32, g: f32, b: f32) -> f32 {
    x * r + y * g + z * b
}

pub fn photo_scale(density: f32, sample: f32, white: f32) -> f32 {
    1.0 - density + density * sample / white
}

// |r| <= h = ln(2)/256. Balancing the cubic error of exp(r) at
// +/-h and +/-h/2 gives slope 1+h*h/8. The tiny slope correction
// fits the rounding boundaries of the macOS arm64 f32 power function.
pub fn photo_residual(r: f64) -> f64 {
    1.0 + r * (1.0000009160913992 + 0.5 * r)
}

// compose/src/adjust/tone.rs: roll-off and symmetric contrast halves.
pub fn light_hermite(t: f32, h: f32, y0: f32, y1: f32, s: f32, e: f32) -> f32 {
    let t2 = t * t;
    let t3 = t * t * t;
    (2.0 * t3 - 3.0 * t2 + 1.0) * y0 + (t3 - 2.0 * t2 + t) * h * s
        + (3.0 * t2 - 2.0 * t3) * y1 + (t3 - t2) * h * e
}

pub fn contrast_half(t: f32, k: f32) -> f32 {
    (1.0 - k) * 0.5 * (t * t * t - 2.0 * t * t + t)
        + (3.0 * t * t - 2.0 * t * t * t) * 0.5
        + (1.0 + k) * 0.5 * (t * t * t - t * t)
}

pub fn legacy_line(v: f32, pre: f32, slope: f32, pivot: f32, post: f32) -> f32 {
    (v + pre - pivot) * slope + pivot + post
}

pub fn bw_gray(low: f32, mid: f32, high: f32, secondary: f32, primary: f32) -> f32 {
    low + (mid - low) * secondary / 100.0 + (high - mid) * primary / 100.0
}

pub fn selected(original: f32, edited: f32, coverage: f32) -> f32 {
    original * (1.0 - coverage) + edited * coverage
}

// Destructive CMYK Threshold uses plain complements, not the ICC preview.
pub fn ink_luma(c: f32, m: f32, y: f32, k: f32) -> f32 {
    let paper = 1.0 - k;
    0.299 * ((1.0 - c) * paper) + 0.587 * ((1.0 - m) * paper) + 0.114 * ((1.0 - y) * paper)
}
