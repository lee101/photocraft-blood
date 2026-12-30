use photocraft_engine_core::session;
use photocraft_io::{ExportOptions, export, import};
use serde_json::Value;
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<Vec<Value>> =
        serde_json::from_slice(&fs::read(dir.join("operations.json")).unwrap()).unwrap();
    let read = |name: &str| {
        import("input.psd", &fs::read(dir.join(name)).unwrap())
            .unwrap()
            .document
    };
    for (i, commands) in cases.into_iter().enumerate() {
        let mut s = session();
        s.add_document(read("input.psd"), None);
        for mut cmd in commands {
            let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
            let mut reply = s.execute(op.as_str().unwrap(), cmd).unwrap();
            if op == "edit.transform.warp" {
                // Runtime IDs are allocated afresh on every PhotoCraft import.
                // Translate to the top-first PSD record ID used by Blood.
                let layers = &s.active().unwrap().doc.layers;
                let index = layers.iter().rev().position(|l| reply["layer"] == l.id.0).unwrap();
                assert_eq!(layers[layers.len() - index - 1].name, "Ink");
                reply["layer"] = Value::from(index + 1);
                fs::write(dir.join(format!("{i}.reply")), reply.to_string()).unwrap();
            }
        }
        let doc = &s.active().unwrap().doc;
        let psd = export(doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(dir.join(format!("{i}.ref.psd")), psd.bytes).unwrap();
        let other = read(&format!("{i}.psd"));
        for (tag, d) in [("ref", doc.as_ref()), ("blood", &other)] {
            let image = photocraft_compose::render(d, d.bounds());
            let mut bytes = Vec::new();
            for p in &image.px {
                bytes.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
                bytes.push((p[3] * 255.).round() as u8);
            }
            fs::write(dir.join(format!("{i}.{tag}.rgba")), bytes).unwrap();
        }
    }
}
