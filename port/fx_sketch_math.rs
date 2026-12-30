// Scalar transitions from PhotoCraft algo/src/artistic_fx.rs.
pub fn relief(v: f32, detail: f32, gx: f32, gy: f32, lx: f32, ly: f32) -> f32 {
    v * 0.5 + 0.25 + (3.0 + detail * 0.4) * (0.0 - (gx * lx + gy * ly))
}

pub fn chalk(tone: f32, area: f32, noise: f32, pressure: f32) -> f32 {
    tone * (0.4 + area / 20.0 * 1.2) + noise * (0.6 + pressure / 5.0 * 0.4) - 0.15
}

pub fn pen(tone: f32, darken: f32, noise: f32) -> f32 {
    tone - darken * tone * (1.0 - tone) + noise
}

pub fn grain(noise: f32, amount: f32) -> f32 {
    (noise - 0.5) * (amount / 20.0) * 0.3
}

pub fn photocopy(blurred: f32, base: f32, darkness: f32) -> f32 {
    (blurred - base - 0.002) * (1.0 + darkness * 0.4)
}

pub fn reticulation(tone: f32, n: f32, density: f32) -> f32 {
    (1.0 - tone) + (n - 0.5) * (0.4 + density / 50.0 * 1.2)
}

pub fn torn(tone: f32, noise: f32, smooth: f32) -> f32 {
    tone + (noise - 0.5) * ((16.0 - smooth) / 15.0 * 0.35)
}

pub fn paper(v: f32, fiber: f32, brightness: f32, contrast: f32) -> f32 {
    (v * (0.85 + 0.25 * fiber) - 0.5) * (contrast / 100.0 * 1.6 + 0.2) + 0.5 + (brightness / 100.0 - 0.5) * 0.8
}

pub fn octave(a: f32, b: f32, c: f32) -> f32 {
    a * 0.57 + b * 0.29 + c * 0.14
}

pub fn slope(gx: f32, gy: f32, lx: f32, ly: f32, k: f32) -> f32 {
    (0.0 - (gx * lx + gy * ly)) * k
}

pub fn ocean_amplitude(m: f32) -> f32 {
    1.9 * m / (1.0 + 0.07 * m) + (m * m) * (m * m) / 2500.0
}

pub fn ocean_drift(m: f32) -> f32 {
    m * m * m / 400.0
}

pub fn ripple(v: f32, magnitude: f32, amplitude: f32, drift: f32) -> f32 {
    v * (0.7 + 0.3 * magnitude) * amplitude + drift
}

pub fn glow(grain: f32, amount: f32, tone: f32, noise: f32) -> f32 {
    let m = tone * (amount / 20.0) * 1.4;
    if noise < grain / 10.0 * 0.3 * (m + 0.15) { m + 0.5 } else { m }
}

pub fn pane_size(s: f32, excess: f32) -> f32 {
    3.0 + 2.3 * s + 0.9 * (excess * excess)
}

pub fn pane_distance(dx: f32, dy: f32, nearest: f32, apart: f32) -> f32 {
    (dx * dx + dy * dy - nearest * nearest) / (2.0 * apart)
}

pub fn crack_tone(v: f32, brightness: f32, depth: f32, crack: f32, shade: f32) -> f32 {
    v * (0.55 + brightness * 0.5) * (1.0 - crack * depth * 0.6) * shade
}

pub fn grain_target(m: f32, contrast: f32) -> f32 {
    if contrast <= 0.5 {
        let flat = (118.0 + 20.0 * m) / 255.0;
        flat + (m - flat) * (contrast * 2.0)
    } else if contrast < 1.0 {
        0.5 + (m - 0.5) / (2.0 - contrast * 2.0)
    } else if m < 0.5 { 0.0 } else { 1.0 }
}

pub fn accent(v: f32, k: f32, eb: f32) -> f32 {
    if eb >= 0.5 { v + (1.0 - v) * k * (eb - 0.5) * 2.0 }
    else { v * (1.0 - k * (0.5 - eb) * 2.0) }
}

pub fn outline(v: f32, light: f32, dark: f32, ink: f32) -> f32 {
    (v + (1.0 - v) * light) * (1.0 - dark) * (1.0 - ink)
}

pub fn sumi(v: f32, ink: f32, contrast: f32) -> f32 {
    v * (1.0 - ink * 0.9 * (0.5 + contrast))
}

pub fn angled_noise(down: f32, up: f32, k: f32) -> f32 {
    (down - 0.5) * (1.0 - k) + (up - 0.5) * k
}

pub fn pencil_coverage(d: f32, pressure: f32, edge: f32, hatch: f32) -> f32 {
    d * (0.55 + pressure) + edge * 3.0 - (1.0 - hatch) * 0.8 + 0.25
}

pub fn lift_fraction(before: f32, area: f32) -> f32 {
    let start = 0.787 * (1.0 - area);
    (before - start) / (1.0 - 0.432 * area - start)
}

pub fn plastic_sigma(smoothness: f32, detail: f32) -> f32 {
    0.5 + smoothness * 0.5 + (15.0 - detail) * 0.2
}

pub fn pastel_grain(stroke: f32, distance: f32) -> f32 {
    (stroke - 0.5) * 0.12 + (0.5 - distance) * 0.06
}

pub fn variance(mean: f32, second: f32) -> f32 {
    second - mean * mean
}

pub fn neon(base: f32, light: f32) -> f32 {
    1.0 - (1.0 - base) * (1.0 - light)
}

// Shared boundary geometry from craft-cutout (a7a019e1).
pub fn cut_fraction(r: f32, g: f32, b: f32, dr: f32, dg: f32, db: f32, length2: f32) -> f32 {
    (r * dr + g * dg + b * db) / length2
}

pub fn cut_cross(x: f32, y: f32, u: f32, v: f32) -> f32 {
    x * v - y * u
}

pub fn cut_wedge(scale: f32, distance: f32) -> f32 {
    0.5 * scale * distance * distance
}
