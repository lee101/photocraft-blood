use photocraft_io::{export, import, ExportOptions};
use serde_json::{Value, json};
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, Value, Value)> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    for (i, (src, clip, text)) in cases.into_iter().enumerate() {
        let open = |name: &str| {
            let data = fs::read(dir.join(format!("{name}.psd"))).unwrap();
            import("input.psd", &data).unwrap().document
        };
        let mut s = photocraft_engine_vector::session();
        s.add_document(open(&src), None);
        if !clip.is_null() {
            s.execute("select.rect", clip).unwrap();
        }
        if !text.is_null() {
            assert!(s.execute("type.create", text.clone()).is_err());
            s.type_tool_working_layer = true;
            let layer = s.execute("type.create", text).unwrap()["layer"].clone();
            s.type_tool_working_layer = false;
            let reply = s.execute("type.createSelection",
                json!({"layer":layer,"removeLayer":true,"fillGlyphs":true})).unwrap();
            fs::write(dir.join(format!("{i}.reply")), reply.to_string()).unwrap();
        }
        let doc = &s.active().unwrap().doc;
        if let Some(mask) = doc.selection.as_ref() {
            let bytes: Vec<u8> = mask.read_region(doc.bounds()).iter().map(|v| (v * 255.).round() as u8).collect();
            fs::write(dir.join(format!("{i}.gray")), bytes).unwrap();
        }
        let reference = export(doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(dir.join(format!("{i}.ref.psd")), reference.bytes).unwrap();
        let actual = open(&i.to_string());
        assert_eq!(actual.mode, doc.mode, "case {i}");
        assert_eq!(actual.color_table, doc.color_table, "case {i}");
        let image = |d: &photocraft_doc::Document| {
            let mut bytes = vec![];
            for p in &photocraft_compose::render(d, d.bounds()).px {
                bytes.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
                bytes.push((p[3] * 255.).round() as u8);
            }
            bytes
        };
        fs::write(dir.join(format!("{i}.rgba")), image(doc)).unwrap();
        fs::write(dir.join(format!("{i}.blood.rgba")), image(&actual)).unwrap();
    }
}
