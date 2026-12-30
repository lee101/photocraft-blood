// Bake the same device-link tables as craft-cms Transform::with_options.
// No color engine or reference binary is needed at runtime.
use craft_cms::{Builtin, Clut, GpuMatrixShaper, Intent, Transform, pipeline::{Pipeline, Stage}};
use std::{env,fs,path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let rgb = Builtin::Srgb.profile();
    let press = Builtin::CoatedCmyk.profile();
    fs::write(dir.join("coated.icc"), press.to_bytes().as_slice()).unwrap();
    for (src,dst,grid,name) in [(rgb,press,33,"separate"),(press,rgb,17,"display")] {
        let transform = Transform::new(src,dst,Intent::RelativeColorimetric,true).unwrap();
        let (n,m) = (transform.inputs(),transform.outputs());
        let mut stages = transform.pipeline().stages().to_vec();
        let mut post = Vec::new();
        if let Some(Stage::InvCurves(cs)) = stages.last() {
            let count = GpuMatrixShaper::OUTPUT_ENTRIES;
            for curve in cs {
                let inv = curve.inverse64_many();
                for i in 0..count {
                    let u = i as f64 / (count-1) as f64;
                    post.push(inv(u*u*u*u).clamp(0.,1.) as f32);
                }
            }
            stages.pop();
            if matches!(stages.last(), Some(Stage::Clamp01)) { stages.pop(); }
        }
        assert_eq!(post.len(),if n==4 { 3*4096 } else { 0 });
        let head = Pipeline::new(n,stages).unwrap();
        let lut = Clut::sample(vec![grid;n],m,|i,o|head.eval(i,o).unwrap()).unwrap();
        let mut data = lut.data().to_vec();
        if n == 4 { data[..3].fill(1.); }
        else { let end = data.len(); data[end-4..].fill(0.); }
        data.extend(post);
        fs::write(dir.join(format!("{name}.f32")), data.iter().flat_map(|x|x.to_le_bytes()).collect::<Vec<_>>()).unwrap();
    }
}
