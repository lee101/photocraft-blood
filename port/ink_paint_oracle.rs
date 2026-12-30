use photocraft_io::import;
use serde_json::Value;
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, Vec<Value>)> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    for (i, (src, steps)) in cases.into_iter().enumerate() {
        let bytes = fs::read(dir.join(format!("{src}.psd"))).unwrap();
        let mut s = photocraft_engine_paint::session();
        s.add_document(import("input.psd", &bytes).unwrap().document, None);
        let mut replies = Vec::new();
        for mut step in steps {
            let op = step.as_object_mut().unwrap().remove("op").unwrap();
            let r = s.execute(op.as_str().unwrap(), step.clone())
                .unwrap_or_else(|e| panic!("{i} {op} {step}: {e}"));
            if op == "edit.fill" || op == "paint.stroke" { replies.push(r); }
        }
        let d = &s.active().unwrap().doc;
        let mut raw = Vec::new();
        for ch in &d.channels {
            raw.extend(ch.surface.read_region(d.bounds()).iter().map(|v| {
                let b = (v * 255.).round() as u8;
                if ch.spot.is_some() { 255-b } else { b }
            }));
        }
        let mut rgb = Vec::new();
        for p in &photocraft_compose::multichannel::inks(d,d.bounds()).px {
            rgb.extend(p[..3].iter().map(|v| (v*255.).round() as u8));
        }
        fs::write(dir.join(format!("{i}.reply")), serde_json::to_vec(&replies).unwrap()).unwrap();
        fs::write(dir.join(format!("{i}.rgb")), rgb).unwrap();
        fs::write(dir.join(format!("{i}.raw")), raw).unwrap();
    }
}
