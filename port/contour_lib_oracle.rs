use photocraft_engine_core::session;
use serde_json::Value;
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let ops: Vec<Value> = serde_json::from_slice(&fs::read(folder.join("library.json")).unwrap()).unwrap();
    let mut s = session();
    for mut cmd in ops {
        let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
        if let Some(path) = cmd["path"].as_str() {
            cmd["path"] = Value::String(folder.join(path).to_str().unwrap().to_owned());
        }
        s.execute(op.as_str().unwrap(), cmd).unwrap();
    }
}
