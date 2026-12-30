// Adapted from PhotoCraft compose/src/adjust/color.rs and io/src/gradient_bake.rs.
pub fn lum(r: f32,g: f32,b: f32) -> f32 {
    0.3*r + 0.59*g + 0.11*b
}

pub fn noise(a: f32,b: f32) -> f32 {
    (a/65536.0-0.5)+0.38*(b/65536.0-0.5)
}

pub fn segment(x: f32,a: f32,b: f32,start: f32,end: f32) -> f32 {
    a+(b-a)*(x-start)/(end-start)
}

pub fn spline(x: f32,y: f32,h: f32,m: f32,n: f32,u: f32,smooth: f32) -> f32 {
    let u2 = u*u;
    let u3 = u*u*u;
    let a = 2.0*u3-3.0*u2+1.0;
    let b = u3-2.0*u2+u;
    let c = 3.0*u2-2.0*u3;
    let d = u3-u2;
    let linear = x+(y-x)*u;
    let curve = a*x+b*h*m+c*y+d*h*n;
    linear+(curve-linear)*smooth
}
