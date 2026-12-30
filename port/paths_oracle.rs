use photocraft_io::{ExportOptions, export, import};
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let read = |name: &str| {
        let data = fs::read(folder.join(format!("{name}.psd"))).unwrap();
        import("paths.psd", &data).unwrap().document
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
    let batches: Vec<Vec<serde_json::Value>> =
        serde_json::from_slice(&fs::read(folder.join("ops.json")).unwrap()).unwrap();
    for (stage, cases) in batches.into_iter().enumerate() {
        for (i, mut cmd) in cases.into_iter().enumerate() {
            let args = cmd.as_object_mut().unwrap();
            let op = args.remove("op").unwrap();
            if let Some(append) = args.remove("append") {
                args.insert("op".to_owned(), append);
            }
            let op = op.as_str().unwrap();
            if op == "path.fill" || op.starts_with("layer.") || cmd["name"] == "layer" {
                cmd["layer"] = json!(id);
            }
            s.execute(op, cmd)
                .unwrap_or_else(|e| panic!("{stage}/{i} {op}: {e:?}"));
            if op == "path.fill" {
                let doc = &s.active().unwrap().doc;
                let pixels: Vec<u8> = doc.layers[1]
                    .surface()
                    .unwrap()
                    .read_region(doc.bounds())
                    .iter()
                    .map(|v| (v * 255.).round() as u8)
                    .collect();
                fs::write(folder.join(format!("{i}.rgba")), pixels).unwrap();
            }
            if stage == 1 {
                snapshot(&s, &i.to_string());
            }
        }
        let editor = read(if stage == 0 { "paths" } else { "final" });
        let doc = &s.active().unwrap().doc;
        assert_eq!(editor.work_path, doc.work_path);
        assert_eq!(editor.paths.len(), doc.paths.len());
        for (a, b) in editor.paths.iter().zip(doc.paths.iter()) {
            assert_eq!(a.name, b.name);
            assert_eq!(a.path, b.path);
        }
        assert_eq!(editor.clipping_path, doc.clipping_path);
        assert_eq!(
            editor.layers[1].vector_mask.as_ref().map(|v| &v.path),
            doc.layers[1].vector_mask.as_ref().map(|v| &v.path)
        );
    }
    let out = export(&s.active().unwrap().doc, "psd", &ExportOptions::default()).unwrap();
    assert!(out.warnings.is_empty(), "{:?}", out.warnings);
    fs::write(folder.join("reply.psd"), out.bytes).unwrap();
}
