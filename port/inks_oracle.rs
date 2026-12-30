use photocraft_doc::Document;
use photocraft_io::{export, import, ExportOptions};
use serde_json::{Value, json};
use std::{env, fs, path::PathBuf};

fn planes(d: &Document) -> Vec<u8> {
    let mut bytes = Vec::new();
    for ch in &d.channels {
        bytes.extend(ch.surface.read_region(d.bounds()).iter().map(|v| (v*255.).round() as u8));
    }
    bytes
}

fn preview(d: &Document) -> Vec<u8> {
    let mut bytes = Vec::new();
    let shown = if d.mode == photocraft_color::ColorMode::Rgb {
        photocraft_compose::flatten(d)
    } else {
        photocraft_compose::multichannel::inks(d,d.bounds())
    };
    for p in &shown.px {
        bytes.extend(p[..3].iter().map(|v| (v*255.).round() as u8));
    }
    bytes
}

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String,Vec<Value>)> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    for (i, (src, steps)) in cases.into_iter().enumerate() {
        let open = |name: &str| {
            let data = fs::read(dir.join(format!("{name}.psd"))).unwrap();
            import("input.psd", &data).unwrap().document
        };
        let mut s = photocraft_engine_vector::session();
        s.add_document(open(&src), None);
        let mut replies = vec![];
        for mut step in steps {
            let op = step.as_object_mut().unwrap().remove("op").unwrap();
            let result = if op == "type.commit" {
                s.type_tool_working_layer = true;
                let l = s.execute("type.create",step).unwrap()["layer"].clone();
                s.type_tool_working_layer = false;
                s.execute("type.createSelection",json!({"layer":l,"removeLayer":true,"fillInks":true}))
            } else { s.execute(op.as_str().unwrap(),step) };
            let r = result.unwrap_or_else(|e| panic!("{i} {op}: {e}"));
            if op == "type.commit" || op == "type.createSelection" || op == "image.mode.rgb" { replies.push(r); }
        }
        let d = &s.active().unwrap().doc;
        let blood = open(&i.to_string());
        assert_eq!(d.mode,blood.mode);
        assert_eq!(d.channels.len(),blood.channels.len());
        for (a,b) in d.channels.iter().zip(&blood.channels) {
            assert_eq!(a.name,b.name,"{i}");
            assert_eq!(a.spot.is_some(),b.spot.is_some(),"{i}");
            assert_eq!(a.indicates,b.indicates,"{i}");
        }
        let reference = export(d,"psd",&ExportOptions::default()).unwrap();
        if d.mode == photocraft_color::ColorMode::Rgb && !d.channels.is_empty() {
            let mut translucent = Document::clone(d);
            translucent.layers[0].locks = Default::default();
            translucent.layers[0].opacity = 0.5;
            let psd = export(&translucent,"psd",&ExportOptions::default()).unwrap();
            fs::write(dir.join(format!("{i}.half.ref.psd")),psd.bytes).unwrap();
        }
        fs::write(dir.join(format!("{i}.ref.psd")),reference.bytes).unwrap();
        fs::write(dir.join(format!("{i}.reply")),serde_json::to_vec(&replies).unwrap()).unwrap();
        fs::write(dir.join(format!("{i}.rgb")),preview(d)).unwrap();
        fs::write(dir.join(format!("{i}.blood.rgb")),preview(&blood)).unwrap();
        fs::write(dir.join(format!("{i}.planes")),planes(d)).unwrap();
        fs::write(dir.join(format!("{i}.blood.planes")),planes(&blood)).unwrap();
    }
}
