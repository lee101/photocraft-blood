// PhotoCraft paint/src/brush.rs: BrushSettings::resize_with_dual_brush.
pub fn scale(old: f32, size: f32, dual: f32) -> f32 {
    if old <= 0.0 || size <= 0.0 { return dual; }
    let value = dual * (size / old);
    if value > 5000.0 { return 5000.0; }
    if value > 0.0 { return value; }
    dual
}
