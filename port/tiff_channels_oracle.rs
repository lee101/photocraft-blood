use photocraft_io::{export, import, ExportOptions};
use serde_json::{json, Value};
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let jobs: Vec<(Vec<Value>, bool)> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    let source = fs::read(dir.join("src.psd")).unwrap();
    for (i, (commands, alpha)) in jobs.into_iter().enumerate() {
        let mut s = photocraft_engine_paint::session();
        s.add_document(import("src.psd", &source).unwrap().document, None);
        for mut step in commands {
            let op = step.as_object_mut().unwrap().remove("op").unwrap();
            s.execute(op.as_str().unwrap(), step).unwrap();
        }
        let d = &s.active().unwrap().doc;
        let mut expected = Vec::new();
        for ch in d.channels.iter().chain(d.quick_mask.iter()) {
            expected.extend(
                ch.surface
                    .read_region(d.bounds())
                    .iter()
                    .map(|v| (v * 255.).round() as u8),
            );
        }
        assert!(!expected.is_empty());
        fs::write(dir.join(format!("{i}.raw")), &expected).unwrap();
        for layered in [true, false] {
            let opts = ExportOptions {
                tiff_layers: layered,
                tiff_transparency: Some(alpha),
                ..Default::default()
            };
            let reference = export(d, "ref.tif", &opts).unwrap();
            let key = if layered { "ref" } else { "flat" };
            fs::write(dir.join(format!("{i}.{key}.tif")), reference.bytes).unwrap();
        }
        for key in ["blood", "copy", "ref", "flat"] {
            let bytes = fs::read(dir.join(format!("{i}.{key}.tif"))).unwrap();
            let mut back = photocraft_engine_paint::session();
            back.add_document(import("back.tif", &bytes).unwrap().document, None);
            let doc = &back.active().unwrap().doc;
            assert_eq!(doc.channels.len(), d.channels.len(), "{i} {key}");
            assert_eq!(
                doc.quick_mask.is_some(),
                d.quick_mask.is_some(),
                "{i} {key}"
            );
            for (a, b) in doc
                .channels
                .iter()
                .chain(doc.quick_mask.iter())
                .zip(d.channels.iter().chain(d.quick_mask.iter()))
            {
                assert_eq!(a.spot.is_some(), b.spot.is_some(), "{i} {key}");
                assert!(
                    a.surface.read_region(doc.bounds()) == b.surface.read_region(d.bounds()),
                    "{i} {key} {}",
                    b.name
                );
            }
            let reply = back.execute("channel.list", json!({})).unwrap();
            fs::write(dir.join(format!("{i}.{key}.reply")), reply.to_string()).unwrap();
        }
    }
}
