// PhotoCraft compose/src/effects/{distance,composite}.rs. Distances in
// OpenShop are centre-to-centre; absorb the half pixel into the band limit.
pub fn band(width: f64, distance: f64) -> f64 {
    let t = width + 1.0 - distance;
    if t < 0.0 { return 0.0; }
    if t > 1.0 { return 1.0; }
    t
}

pub fn crossing(p: f64, q: f64, a: f64, b: f64) -> f64 {
    ((b + q*q) - (a + p*p)) / (2.0*q - 2.0*p)
}

pub fn outside_share(shape: f64, layer: f64) -> f64 {
    let outside = 1.0 - shape;
    if outside <= 0.000001 { return 0.0; }
    let rest = 1.0 - layer;
    if rest <= outside { return 1.0; }
    outside / rest
}
