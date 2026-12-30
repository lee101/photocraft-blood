use photocraft_io::{export, import_tiff_page, ExportOptions};
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    for name in fs::read_to_string(dir.join("inputs.txt")).unwrap().lines() {
        let bytes = fs::read(dir.join(name)).unwrap();
        let info = photocraft_codecs::tiff_info(&bytes).unwrap();
        assert_eq!(info.pages.len(), 8, "{name}");
        for i in 0..8 {
            let mut doc = import_tiff_page(name, &bytes, Some(i))
                .unwrap_or_else(|e| panic!("{name}/{i}: {e:?}"))
                .document;
            doc.metadata.psd_merged = None;
            let stem = format!("{name}.{i}");
            let mut pixels = Vec::new();
            for p in &photocraft_compose::render(&doc, doc.bounds()).px {
                pixels.extend(p.iter().map(|v| (v * 255.).round() as u8));
            }
            fs::write(dir.join(format!("{stem}.rgba")), pixels).unwrap();
            if !name.starts_with("bits") {
                let psd = export(&doc, "psd", &ExportOptions::default()).unwrap();
                fs::write(dir.join(format!("{stem}.ref.psd")), psd.bytes).unwrap();
            }
        }
    }
}
