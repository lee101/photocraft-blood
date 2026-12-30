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
    let (cases, edit, first_arrow, arrow_edit, first_outline, outline_edit, first_ramp, ramp_edits, first_texture): (
        Vec<Vec<Value>>,
        Value,
        usize,
        Value,
        usize,
        Value,
        usize, Value, usize,
    ) = serde_json::from_slice(&fs::read(folder.join("ops.json")).unwrap()).unwrap();
    let (count, mut redraw): (usize, Value) =
        serde_json::from_slice(&fs::read(folder.join("placement.json")).unwrap()).unwrap();
    redraw.as_object_mut().unwrap().remove("op");
    for i in 0..count {
        let mut s = session();
        let doc = read(&format!("placed{i}"));
        redraw["layer"] = json!(doc.layers[1].id.0);
        s.add_document(doc, None);
        s.execute("shape.edit", redraw.clone()).unwrap();
        snapshot(&s, &format!("placed{i}"));
    }
    // Shape paints resolve the document's embedded patterns, not session presets.
    let mut library = session();
    library.add_document(read("input"), None);
    for key in ["Weave", "Bricks"] {
        library.execute("layer.newFillLayer.pattern", json!({"pattern": key})).unwrap();
    }
    let mut patterns = library.active().unwrap().doc.patterns.clone();
    patterns.extend(photocraft_io::pattern_map::read_pat(&fs::read(folder.join("tile.pat")).unwrap()).unwrap());
    for (i, ops) in cases.into_iter().enumerate() {
        let mut s = session();
        let mut document = read("input");
        if i >= first_texture {
            document.patterns = patterns.clone();
        }
        s.add_document(document, None);
        let mut result = Value::Null;
        for mut cmd in ops {
            let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
            if let Some(value) = cmd.as_object_mut().unwrap().remove("append") {
                cmd["op"] = value;
            }
            if cmd.get("addTo").is_some() {
                cmd["addTo"] = result["layer"].clone();
            }
            result = s.execute(op.as_str().unwrap(), cmd).unwrap();
            if op == "path.toSelection" {
                let doc = &s.active().unwrap().doc;
                let mask: Vec<u8> = doc
                    .selection
                    .as_ref()
                    .unwrap()
                    .read_region(doc.bounds())
                    .iter()
                    .map(|v| (v * 255.).round() as u8)
                    .collect();
                fs::write(folder.join(format!("{i}.mask")), mask).unwrap();
            }
        }
        snapshot(&s, &i.to_string());
        let out = export(&s.active().unwrap().doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(folder.join(format!("{i}.ref.psd")), out.bytes).unwrap();
        let mut other = session();
        let imported = read(&i.to_string());
        let id = imported.layers[1].id.0;
        other.add_document(imported, None);
        snapshot(&other, &format!("{i}.cache"));
        let info = other.execute("shape.info", json!({"layer":id})).unwrap();
        println!("{i}: {} -> {}", result["kind"], info["kind"]);
        assert_eq!(info["name"], result["name"]);
        // PSD quantizes locations and midpoints, and may separate stop alpha.
        let expected = if i >= first_ramp {
            let mut reference = session();
            let doc = read(&format!("{i}.ref"));
            let layer = doc.layers[1].id.0;
            if matches!(doc.layers[1].content, photocraft_doc::LayerContent::Fill(_)) {
                // PhotoCraft writes no vstk for unstroked patterns and reopens those
                // as masked fills. OpenShop keeps the shape editable via vstk.
                assert!(i >= first_texture && result["fill"]["pattern"].is_string());
                assert!(result["stroke"].is_null());
                reference.add_document(doc, None);
                snapshot(&reference, &format!("{i}.masked"));
                result.clone()
            } else {
                reference.add_document(doc, None);
                reference.execute("shape.info", json!({"layer":layer})).unwrap()
            }
        } else {
            result.clone()
        };
        assert_eq!(info["fill"], expected["fill"]);
        assert_eq!(info["stroke"], expected["stroke"]);
        assert_eq!(info["useAlignedRendering"], result["useAlignedRendering"], "case {i}");
        if matches!(
            result["kind"].as_str(),
            Some("rect" | "roundedRect" | "ellipse" | "line")
        ) {
            assert_eq!(info["live"], result["live"]);
        }
        if i >= first_outline {
            let mut params = if i >= first_ramp {
                ramp_edits[i - first_ramp].clone()
            } else {
                outline_edit.clone()
            };
            params.as_object_mut().unwrap().remove("op");
            params["layer"] = json!(id);
            other.execute("shape.edit", params).unwrap();
            snapshot(&other, &format!("outline{i}"));
        } else if i == 1 || (i >= first_arrow && result["kind"] == "line") {
            let mut params = if i == 1 {
                edit.clone()
            } else {
                arrow_edit.clone()
            };
            params.as_object_mut().unwrap().remove("op");
            params["layer"] = json!(id);
            other.execute("shape.edit", params).unwrap();
            let name = if i == 1 {
                "edit".to_owned()
            } else {
                format!("arrow{i}")
            };
            snapshot(&other, &name);
        }
    }
}
