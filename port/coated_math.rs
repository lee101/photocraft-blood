// craft-cms clut.rs tetrahedral interpolation and transform.rs axial blend.
pub fn tetra(v0: f32, v1: f32, v2: f32, v3: f32, a: f32, b: f32, c: f32) -> f32 {
    v0 + (v1 - v0) * a + (v2 - v1) * b + (v3 - v2) * c
}

pub fn between(lo: f32, hi: f32, t: f32) -> f32 {
    lo + (hi - lo) * t
}
