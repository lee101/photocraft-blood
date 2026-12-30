use photocraft_engine_core::{session, Session};
use photocraft_io::{export, import, ExportOptions};
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, Vec<serde_json::Value>)> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    let open = |name: &str| {
        let data = fs::read(dir.join(format!("{name}.psd"))).unwrap();
        let mut s = session();
        s.add_document(import("input.psd", &data).unwrap().document, None);
        s
    };
    let render = |s: &Session, tag: &str| {
        let d = &s.active().unwrap().doc;
        let image = photocraft_compose::render(d, d.bounds());
        let mut bytes = Vec::new();
        for p in &image.px {
            bytes.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
            bytes.push((p[3] * 255.).round() as u8);
        }
        fs::write(dir.join(format!("{tag}.rgba")), bytes).unwrap();
    };
    for (i, (src, steps)) in cases.into_iter().enumerate() {
        println!("case {i}");
        let mut s = open(&src);
        for mut step in steps {
            let op = step.as_object_mut().unwrap().remove("op").unwrap();
            s.execute(op.as_str().unwrap(), step).unwrap();
        }
        render(&s, &format!("{i}.live"));
        let psd = export(&s.active().unwrap().doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(dir.join(format!("{i}.type.ref.psd")), psd.bytes).unwrap();
        let mut other = open(&i.to_string());
        for (session, tag) in [(&mut s, "edit"), (&mut other, "blood")] {
            session
                .execute("type.edit", json!({"antialias":"sharp"}))
                .unwrap();
            render(session, &format!("{i}.{tag}"));
        }
        let work = s.execute("type.createWorkPath", json!({})).unwrap();
        fs::write(dir.join(format!("{i}.reply")), work.to_string()).unwrap();
        s.execute("type.convertToShape", json!({})).unwrap();
        render(&s, &format!("{i}.shape"));
        let psd = export(&s.active().unwrap().doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(dir.join(format!("{i}.ref.psd")), psd.bytes).unwrap();
    }
}
