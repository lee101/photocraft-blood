// Specialize PhotoCraft algo/src/resample.rs for the Blood tap planner.
pub fn center(o: f64, scale: f64) -> f64 {
    (o + 0.5) / scale - 0.5
}

pub fn keys_inner(x: f64, a: f64) -> f64 {
    (a+2.0)*x*x*x-(a+3.0)*x*x+1.0
}

pub fn keys_outer(x: f64, a: f64) -> f64 {
    a*(x*x*x-5.0*x*x+8.0*x-4.0)
}

pub fn accumulate(sum: f32, sample: f32, weight: f32) -> f32 {
    sum+sample*weight
}
