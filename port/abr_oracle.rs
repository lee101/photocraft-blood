use photocraft_io::abr_map::read_abr;
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let root = PathBuf::from(env::args_os().nth(1).unwrap());
    let seed = root.join("v10.abr");
    if seed.exists() {
        let mut writer = photocraft_io::abr_map::export::AbrWriter::default();
        for preset in read_abr(&fs::read(seed).unwrap(), "Imported").unwrap().presets {
            writer.add(&preset,vec!["Sketch".to_string()]).unwrap();
        }
        fs::write(root.join("export.abr"),writer.finish().unwrap().bytes).unwrap();
    }
    for entry in fs::read_dir(&root).unwrap() {
        let path = entry.unwrap().path();
        if !path.extension().is_some_and(|e| e == "abr") {
            continue;
        }
        let file = read_abr(&fs::read(&path).unwrap(), "Imported").unwrap();
        let mut settings = vec![];
        for p in file.presets {
            let b = p.brush;
            if file.version >= 6 {
                settings.push(json!({"name":p.name, "brush":b,"captured":p.captures.tool_settings,"folder":p.folder}));
                continue;
            }
            assert!(!p.captures.tool_settings);
            settings.push(json!({"name":p.name, "brush":{
                "size":b.size, "hardness":b.hardness, "roundness":b.roundness,
                "angle":b.angle, "spacing":b.spacing, "aliased":b.aliased, "tip":b.tip
            }}));
        }
        fs::write(path.with_extension("reference"),serde_json::to_vec(&settings).unwrap()).unwrap();
    }
}
