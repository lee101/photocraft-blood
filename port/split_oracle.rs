use photocraft_io::{export, import, ExportOptions};
use serde_json::Value;
use std::{env,fs,path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let render = dir.join("render-layers").exists();
    let cases: Vec<(Vec<String>,Vec<Value>)> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    for (i,(sources,steps)) in cases.into_iter().enumerate() {
        let mut s = photocraft_engine_paint::session();
        for src in sources {
            let name = format!("{src}.psd");
            let bytes = fs::read(dir.join(&name)).unwrap();
            let mut doc = import(&name,&bytes).unwrap().document;
            // Test composition, not pass-through of the author's saved preview.
            if render { doc.metadata.psd_merged = None; }
            s.add_document(doc,None);
        }
        let mut replies = vec![];
        for mut step in steps {
            let op = step.as_object_mut().unwrap().remove("op").unwrap();
            let op = op.as_str().unwrap();
            let value = s.execute(op,step.clone()).unwrap_or_else(|e| panic!("{i} {op} {step}: {e}"));
            if op != "channel.target" { replies.push(value); }
        }
        for (j,st) in s.documents().iter().enumerate() {
            let file = export(&st.doc,"psd",&ExportOptions::default()).unwrap();
            fs::write(dir.join(format!("{i}-{j}.ref.psd")),file.bytes).unwrap();
        }
        fs::write(dir.join(format!("{i}.reply")),serde_json::to_vec(&replies).unwrap()).unwrap();
    }
}
