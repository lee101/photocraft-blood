// Start from the same GRAY8 input bytes, never the candidate's modified result.
use photocraft_io::import;
use serde_json::Value;
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(usize, Vec<Value>)> =
        serde_json::from_slice(&fs::read(folder.join("modify.json")).unwrap()).unwrap();
    for (i, (seed, commands)) in cases.into_iter().enumerate() {
        let data = fs::read(folder.join(format!("seed{seed}.psd"))).unwrap();
        let mut doc = import("input.psd", &data).unwrap().document;
        // The layer mask only transports the seed; do not composite through it.
        doc.selection = doc.layers[1].mask.take().map(|mask| mask.surface);
        let mut s = photocraft_engine_core::session();
        s.add_document(doc, None);
        let mut replies = Vec::new();
        for mut command in commands {
            let name = command.as_object_mut().unwrap().remove("op").unwrap();
            let reply = s.execute(name.as_str().unwrap(), command).unwrap();
            if name == "view.gamutWarning" {
                fs::write(folder.join(format!("{i}.report")), reply.to_string()).unwrap();
            }
            if matches!(name.as_str(), Some("select.transformSelection" | "select.lasso" | "select.rect" | "select.all" | "select.deselect" | "select.inverse")) {
                replies.push(reply);
            }
        }
        if !replies.is_empty() {
            fs::write(folder.join(format!("{i}.report")), serde_json::to_vec(&replies).unwrap()).unwrap();
        }
        let doc = &s.active().unwrap().doc;
        let bytes: Vec<u8> = match &doc.selection {
            Some(m) => m.read_region(doc.bounds()).iter().map(|v| (v * 255.).round() as u8).collect(),
            None => vec![0; doc.bounds().size().area() as usize],
        };
        fs::write(folder.join(format!("{i}.gray")), bytes).unwrap();
    }
}
