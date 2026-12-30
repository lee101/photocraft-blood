use photocraft_io::abr_map::{export::AbrWriter, read_abr};
use serde_json::{json, Value};
use std::{env, fs, path::PathBuf};

fn settings(bytes: &[u8]) -> Vec<Value> {
    read_abr(bytes, "Imported").unwrap().presets.into_iter().map(|p| {
        json!({"name":p.name, "brush":p.brush, "captured":p.captures.tool_settings,
               "size":p.captures.size, "folder":p.folder})
    }).collect()
}

fn main() {
    let root = PathBuf::from(env::args_os().nth(1).unwrap());
    for entry in fs::read_dir(root).unwrap() {
        let path = entry.unwrap().path();
        if !path.extension().is_some_and(|e| e == "source") {
            continue;
        }
        let mut writer = AbrWriter::default();
        for p in read_abr(&fs::read(&path).unwrap(), "Imported").unwrap().presets {
            writer.add(&p, p.folder.clone()).unwrap();
        }
        let expected = settings(&writer.finish().unwrap().bytes);
        let actual = settings(&fs::read(path.with_extension("abr")).unwrap());
        for (suffix, data) in [("expected", expected), ("actualref", actual)] {
            fs::write(path.with_extension(suffix), serde_json::to_vec(&data).unwrap()).unwrap();
        }
    }
}
