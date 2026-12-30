// PhotoCraft algo/src/color_to_alpha.rs. The first threshold wins if they cross.
pub fn remap(distance: f32, clear: f32, opaque: f32) -> f32 {
    if distance <= clear {
        0.0
    } else if distance >= opaque {
        1.0
    } else {
        (distance - clear) / (opaque - clear)
    }
}

pub fn unmix(pixel: f32, key: f32, opacity: f32) -> f32 {
    if opacity <= 0.0 {
        key
    } else {
        key + (pixel - key) / opacity
    }
}

pub fn mix(src: f32, dst: f32, old_weight: f32, new_weight: f32, alpha: f32) -> f32 {
    (src * old_weight + dst * new_weight) / alpha
}
