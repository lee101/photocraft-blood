// Run in the pinned engine-core crate. Compare editable data, not PSD previews.
use photocraft_io::{ExportOptions, export, import};
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let data = fs::read(folder.join("input.psd")).unwrap();
    let doc = import("input.psd", &data).unwrap().document;
    let a = doc.layers[0].id.0;
    let b = doc.layers[1].id.0;
    let mut s = photocraft_engine_core::session();
    s.add_document(doc, None);
    let mut layer = b;
    for step in [
        "fromTransparency",
        "linked",
        "enabled",
        "moveTo",
        "hideTop",
        "apply",
        "revealSelection",
        "hideSelection",
        "revealAll",
        "hideAll",
        "delete",
        "transfer",
    ] {
        if step == "apply" {
            layer = a;
        }
        if matches!(step, "hideSelection" | "revealSelection") {
            s.execute("select.rect", json!({"x":10,"y":17,"width":55,"height":90}))
                .unwrap();
        }
        let params = if step == "moveTo" {
            json!({"layer":b, "to":a, "copy":true})
        } else {
            json!({"layer":layer})
        };
        let (op, params) = match step {
            "hideTop" => ("hideAll", params),
            "transfer" => ("moveTo", json!({"layer": b, "to": a})),
            _ => (step, params),
        };
        s.execute(&format!("layer.layerMask.{op}"), params)
            .unwrap();
        let doc = &s.active().unwrap().doc;
        assert!(doc.selection.is_none());
        let mut bytes = Vec::new();
        for l in doc.layers.iter() {
            let surf = l.surface().unwrap();
            for y in 0..256 {
                for x in 0..256 {
                    bytes.push((surf.rgba(x, y)[3] * 255.).round() as u8);
                }
            }
            if let Some(m) = &l.mask {
                bytes.extend([1, m.enabled as u8, m.linked as u8]);
                bytes.extend(
                    m.surface
                        .read_region(doc.bounds())
                        .iter()
                        .map(|v| (v * 255.).round() as u8),
                );
            } else {
                bytes.push(0);
            }
        }
        let image = photocraft_compose::render(doc, doc.bounds());
        bytes.extend(image.px.iter().map(|p| (p[3] * 255.).round() as u8));
        fs::write(folder.join(format!("{step}.bin")), bytes).unwrap();
        if step == "moveTo" {
            let out = export(doc, "psd", &ExportOptions::default()).unwrap();
            assert!(out.warnings.is_empty(), "{:?}", out.warnings);
            fs::write(folder.join("reply.psd"), out.bytes).unwrap();
        }
    }
}
