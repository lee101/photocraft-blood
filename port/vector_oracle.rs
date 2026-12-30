use photocraft_io::{ExportOptions, export, import};
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let read = |name: &str| {
        let data = fs::read(folder.join(format!("{name}.psd"))).unwrap();
        import("mask.psd", &data).unwrap().document
    };
    let doc = read("input");
    let id = doc.layers[1].id.0;
    let mut s = photocraft_engine_core::session();
    s.add_document(doc, None);
    let snapshot = |s: &photocraft_engine_core::Session, name: &str| {
        let doc = &s.active().unwrap().doc;
        let image = photocraft_compose::render(doc, doc.bounds());
        let alpha: Vec<u8> = image
            .px
            .iter()
            .map(|p| (p[3] * 255.).round() as u8)
            .collect();
        fs::write(folder.join(format!("{name}.alpha")), alpha).unwrap();
    };
    let cases: Vec<serde_json::Value> =
        serde_json::from_slice(&fs::read(folder.join("ops.json")).unwrap()).unwrap();
    for (i, mut cmd) in cases.into_iter().enumerate() {
        let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
        cmd["layer"] = json!(id);
        s.execute(op.as_str().unwrap(), cmd).unwrap();
        snapshot(&s, &i.to_string());
        let editor = read(&i.to_string());
        let doc = &s.active().unwrap().doc;
        let a = &doc.layers[1].vector_mask;
        let b = &editor.layers[1].vector_mask;
        assert_eq!(a.is_some(), b.is_some(), "{i}");
        if let (Some(x), Some(y)) = (a, b) {
            assert_eq!(x.path, y.path, "{i}");
            assert_eq!(
                (x.feather, x.linked, x.enabled),
                (y.feather, y.linked, y.enabled),
                "{i}"
            );
            assert!((x.density - y.density).abs() < 0.002);
            if doc.layers[1].mask.as_ref().is_some_and(|m| m.feather > 0.) {
                let out = export(doc, "psd", &ExportOptions::default()).unwrap();
                assert!(out.warnings.is_empty(), "{:?}", out.warnings);
                fs::write(folder.join("reply.psd"), out.bytes).unwrap();
            }
        }
    }
}
