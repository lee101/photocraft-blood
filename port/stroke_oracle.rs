use photocraft_io::import;
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let data = fs::read(folder.join("input.psd")).unwrap();
    let batches: Vec<Vec<serde_json::Value>> =
        serde_json::from_slice(&fs::read(folder.join("ops.json")).unwrap()).unwrap();
    for (i, batch) in batches.into_iter().enumerate() {
        let doc = import("input.psd", &data).unwrap().document;
        let id = doc.layers[1].id.0;
        let mut s = photocraft_engine_paint::session();
        s.add_document(doc, None);
        for mut cmd in batch {
            let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
            if op == "path.stroke" || op.as_str().unwrap().starts_with("layer.") {
                cmd["layer"] = json!(id);
            }
            s.execute(op.as_str().unwrap(), cmd).unwrap();
        }
        let doc = &s.active().unwrap().doc;
        let pixels: Vec<u8> = doc.layers[1]
            .surface()
            .unwrap()
            .read_region(doc.bounds())
            .iter()
            .map(|v| (v * 255.).round() as u8)
            .collect();
        fs::write(folder.join(format!("{i}.rgba")), pixels).unwrap();
        if let Some(mask) = &doc.layers[1].mask {
            let values: Vec<u8> = mask.surface.read_region(doc.bounds()).iter()
                .map(|v| (v * 255.).round() as u8).collect();
            fs::write(folder.join(format!("{i}.mask")), values).unwrap();
        }
    }
}
