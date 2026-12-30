use photocraft_io::{ExportOptions, export, import};
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let tolerances: Vec<f64> =
        serde_json::from_slice(&fs::read(folder.join("tolerance.json")).unwrap()).unwrap();
    for (i, tol) in tolerances.into_iter().enumerate() {
        let bytes = fs::read(folder.join(format!("{i}.psd"))).unwrap();
        let mut doc = import("mask.psd", &bytes).unwrap().document;
        // Discard the candidate path. Only use the raw layer mask as the selection input.
        doc.work_path = None;
        doc.selection = Some(doc.layers[1].mask.as_ref().unwrap().surface.clone());
        let mut s = photocraft_engine_core::session();
        s.add_document(doc, None);
        let info = s
            .execute("select.toWorkPath", json!({"tolerance":tol}))
            .unwrap();
        println!("{i} {info:?}");
        s.execute("path.toSelection", json!({})).unwrap();
        let doc = &s.active().unwrap().doc;
        let alpha: Vec<u8> = doc
            .selection
            .as_ref()
            .unwrap()
            .read_region(doc.bounds())
            .into_iter()
            .map(|v| (v * 255.).round() as u8)
            .collect();
        fs::write(folder.join(format!("{i}.alpha")), alpha).unwrap();
        let out = export(doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(folder.join(format!("{i}.ref.psd")), out.bytes).unwrap();
    }
}
