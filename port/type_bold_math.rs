pub fn spacing(size: f32, italic: bool) -> f32 {
    if italic { 59.0 / 2048.0 * size } else { 55.0 / 2048.0 * size }
}

pub fn radius(size: f32) -> f32 {
    let floor = if size / 40.0 < 0.45 { size / 40.0 } else { 0.45 };
    if size / 72.0 > floor { size / 72.0 } else { floor }
}

pub fn miter(r: f64, turn: f64, edge: f64, d: f64, length: f64) -> f64 {
    let k = if r * turn <= edge * d { r / d } else { edge / turn };
    if turn < 0.0 && k > 2.0 * r / length { 2.0 * r / length } else { k }
}
