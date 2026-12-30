// Adapted from PhotoCraft compose/src/adjust/color.rs.
pub fn ordinary(t: f32, x: f32, z: f32, v: f32) -> f32 {
    0.85*t + x*(0.14 + z*(0.17 + v*(1.87 - 1.59*t + 0.42*z)))
}

pub fn skin(t: f32, x: f32, z: f32, v: f32) -> f32 {
    0.83*t + x*(t*(1.459*v - 1.826) + z*(0.626*v + 0.299*t))
}

pub fn reduced(t: f32, a: f32) -> f32 {
    t*(1.0-a/4.0)*(1.0-a+a*t*(1.0+t)/2.0)
}

pub fn tetra(a: f32,b: f32,c: f32,d: f32,x: f32,y: f32,z: f32) -> f32 {
    (1.0-x)*a + (x-y)*b + (y-z)*c + z*d
}
