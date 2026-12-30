use photocraft_engine_core::{session, Session};
use photocraft_io::{export, import, ExportOptions};
use serde_json::{json, Value};
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, Value)> =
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
    for (i, (src, mut cmd)) in cases.into_iter().enumerate() {
        println!("case {i}");
        let mut s = open(&src);
        let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
        let mut reply = s.execute(op.as_str().unwrap(), cmd).unwrap();
        let state = s.active().unwrap();
        reply.as_object_mut().unwrap().remove("layer");
        fs::write(dir.join(format!("{i}.reply")), reply.to_string()).unwrap();
        render(&s, &format!("{i}.live"));
        let psd = export(&state.doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(dir.join(format!("{i}.ref.psd")), psd.bytes).unwrap();
        let mut other = open(&i.to_string());
        for (session, suffix) in [(&mut s, "edited"), (&mut other, "blood")] {
            session
                .execute("type.edit", json!({"text":"BOOK"}))
                .unwrap();
            render(session, &format!("{i}.{suffix}"));
        }
    }
}
