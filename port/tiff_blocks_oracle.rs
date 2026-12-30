use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    for name in fs::read_to_string(dir.join("inputs.txt")).unwrap().lines() {
        let bytes = fs::read(dir.join(name)).unwrap();
        let doc = photocraft_io::import(name, &bytes)
            .unwrap_or_else(|err| panic!("{name}: {err:?}"))
            .document;
        if name.starts_with("inks-") {
            assert_eq!(doc.channels.len(), 2);
            assert!(doc.quick_mask.is_some());
            let mut plates = Vec::new();
            for ch in doc.channels.iter().chain(doc.quick_mask.iter()) {
                plates.extend(
                    ch.surface
                        .read_region(doc.bounds())
                        .iter()
                        .map(|v| (v * 255.).round() as u8),
                );
            }
            fs::write(dir.join(format!("{name}.plates")), plates).unwrap();
            continue;
        }
        let image = photocraft_compose::render(&doc, doc.bounds());
        let mut out = Vec::new();
        for p in &image.px {
            out.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
            out.push((p[3] * 255.).round() as u8);
        }
        fs::write(dir.join(format!("{name}.rgba")), out).unwrap();
    }
}
