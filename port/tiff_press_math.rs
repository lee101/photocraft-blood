// TIFF Separated stores ascending ink density. PSD and OpenShop store
// inverted KCMY. Alpha is an independent, non-inverted sample.
pub fn deposit(plate: u32, sample: u32, shift: u32) -> u32 {
    (plate & (0xffffffff ^ (255 << shift))) | ((255 - sample) << shift)
}

pub fn straight(density: u32, alpha: u32) -> u32 {
    if alpha == 0 { 0 } else if density >= alpha { 255 } else {
        (density * 255 + alpha / 2) / alpha
    }
}

pub fn matte(density: u32, alpha: u32) -> u32 {
    (density * alpha + 127) / 255
}
