use serde_json::{Value, json};
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<Vec<Value>> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    for (i, steps) in cases.into_iter().enumerate() {
        let mut s = photocraft_engine_vector::session();
        s.execute("file.new", json!({"width":256,"height":256})).unwrap();
        let mut replies = Vec::new();
        let mut layer = Value::Null;
        for mut step in steps {
            let op = step.as_object_mut().unwrap().remove("op").unwrap();
            if step.get("layer").is_some() {
                step["layer"] = layer.clone();
            }
            let result = s.execute(op.as_str().unwrap(), step)
                .unwrap_or_else(|e| panic!("case {i}, {op}: {e}"));
            if op == "type.create" { layer = result["layer"].clone(); }
            if op == "type.createSelection" { replies.push(result); }
        }
        let doc = &s.active().unwrap().doc;
        let bytes: Vec<u8> = match &doc.selection {
            Some(m) => m.read_region(doc.bounds()).iter().map(|v| (v * 255.).round() as u8).collect(),
            None => vec![0; 256*256],
        };
        fs::write(dir.join(format!("{i}.gray")), bytes).unwrap();
        fs::write(dir.join(format!("{i}.reply")), serde_json::to_vec(&replies).unwrap()).unwrap();
    }
}
