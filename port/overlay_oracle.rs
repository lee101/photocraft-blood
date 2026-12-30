use photocraft_engine_core::{Session, session};
use photocraft_io::{ExportOptions, export, import};
use serde_json::{Value, json};
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let read = |name: &str| {
        let data = fs::read(folder.join(format!("{name}.psd"))).unwrap();
        import("input.psd", &data).unwrap().document
    };
    let snapshot = |s: &Session, name: &str| {
        let doc = &s.active().unwrap().doc;
        let image = photocraft_compose::render(doc, doc.bounds());
        let mut bytes = Vec::new();
        for p in &image.px {
            bytes.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
            bytes.push((p[3] * 255.).round() as u8);
        }
        fs::write(folder.join(format!("{name}.rgba")), bytes).unwrap();
    };
    let cases: Vec<(Vec<Value>, Value)> =
        serde_json::from_slice(&fs::read(folder.join("ops.json")).unwrap()).unwrap();
    for (i, (ops, edit)) in cases.into_iter().enumerate() {
        println!("case {i}");
        let mut s = session();
        let external = ops[0]["op"] == "open";
        let src = if external {
            ops[0]["path"]
                .as_str()
                .unwrap()
                .strip_suffix(".psd")
                .unwrap()
        } else {
            "input"
        };
        s.add_document(read(src), None);
        for mut cmd in ops.into_iter().skip(usize::from(external)) {
            let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
            if op == "pattern.import" {
                cmd["path"] = json!(folder.join(cmd["path"].as_str().unwrap()));
            }
            s.execute(op.as_str().unwrap(), cmd).unwrap();
        }
        snapshot(&s, &i.to_string());
        let out = export(&s.active().unwrap().doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(folder.join(format!("{i}.ref.psd")), out.bytes).unwrap();
        for (src, tag) in [(i.to_string(), "cache"), (format!("{i}.ref"), "ref")] {
            let mut other = session();
            let imported = read(&src);
            let layer = imported.layers.last().unwrap();
            let id = layer.id.0;
            let expected = &s.active().unwrap().doc.layers.last().unwrap().effects;
            assert_eq!(layer.effects.items.len(), expected.items.len());
            assert_eq!(layer.effects.enabled, expected.enabled);
            assert_eq!(
                layer.name,
                s.active().unwrap().doc.layers.last().unwrap().name
            );
            assert_eq!(
                layer.mask.is_some(),
                s.active()
                    .unwrap()
                    .doc
                    .layers
                    .last()
                    .unwrap()
                    .mask
                    .is_some()
            );
            other.add_document(imported, None);
            snapshot(&other, &format!("{i}.{tag}"));
            let mut params = edit.clone();
            let op = params.as_object_mut().unwrap().remove("op").unwrap();
            params["layer"] = json!(id);
            other.execute(op.as_str().unwrap(), params).unwrap();
            snapshot(&other, &format!("{i}.{tag}.edit"));
        }
    }
}
