// Export the same sRGB-monitor display tables used by the PhotoCraft canvas.
// The comparison path samples those tables through craft-cms, not OpenShop.
use photocraft_engine_core::color_cmds::ColorExt;
use serde_json::{json, Value};
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let jobs: Vec<Vec<Value>> = serde_json::from_slice(&fs::read(dir.join("proof.json")).unwrap()).unwrap();
    let source = fs::read(dir.join("source.png")).ok();
    for (index, ops) in jobs.into_iter().enumerate() {
        let mut s = photocraft_engine_core::session();
        if let Some(data) = &source {
            s.add_document(photocraft_io::import("source.png", data).unwrap().document, None);
        } else {
            s.execute("file.new", json!({"width": 8, "height": 8, "mode":"rgb","depth":8})).unwrap();
        }
        let mut replies = vec![];
        for mut op in ops {
            let name = op.as_object_mut().unwrap().remove("op").unwrap();
            replies.push(s.execute(name.as_str().unwrap(), op).unwrap());
        }
        fs::write(dir.join(format!("{index}.report")), serde_json::to_vec(&replies).unwrap()).unwrap();
        let doc = &s.active().unwrap().doc;
        let bytes = s.color().gpu_canvas_lut_for(doc, 33, None).unwrap();
        if source.is_none() {
            if index % 16 == 0 && index < 160 {
                let profile = &s.color().proof(doc.id).setup.profile;
                let check = craft_cms::GamutCheck::new(craft_cms::Builtin::Srgb.profile(), profile, 4.).unwrap();
                let mut data = Vec::new();
                for i in 0..33*33*33 {
                    let v = [i/1089, (i/33)%33, i%33].map(|c| c as f32 / 32.);
                    data.extend(check.delta_e(&v).unwrap().to_le_bytes());
                }
                fs::write(dir.join(format!("{}.f32",index/16)),data).unwrap();
            }
            fs::write(dir.join(format!("{index}.lut")), bytes.unwrap()).unwrap();
            continue;
        }
        let mut image = photocraft_compose::flatten(doc);
        if let Some(texels) = bytes {
            let at = |rgb: [f32;3]| {
                let [x,y,z] = rgb.map(|v| (v*32.).round() as usize);
                let i = (x+33*y+1089*z)*4;
                [0,1,2,3].map(|j| f32::from(texels[i+j])/255.)
            };
            let table = craft_cms::Lut3d::from_fn(33, |v| {let [r,g,b,_]=at(v); [r,g,b]}).unwrap();
            let warn = craft_cms::Lut3d::from_fn(33, |v| [at(v)[3];3]).unwrap();
            for pixel in &mut image.px {
                let rgb = [pixel[0],pixel[1],pixel[2]];
                let c = if warn.sample(rgb)[0] > 0.5 { [0.6;3] } else { table.sample(rgb) };
                pixel[..3].copy_from_slice(&c);
            }
        }
        fs::write(dir.join(format!("{index}.rgba")),image.to_rgba8().pixels).unwrap();
    }
}
