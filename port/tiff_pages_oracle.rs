use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    for name in fs::read_to_string(dir.join("inputs.txt")).unwrap().lines() {
        let bytes = fs::read(dir.join(name)).unwrap();
        let info = photocraft_codecs::tiff_info(&bytes).unwrap();
        assert!(info.complete);
        fs::write(
            dir.join(format!("{name}.default")),
            info.default_page().unwrap().to_string(),
        )
        .unwrap();
        for i in 0..=info.pages.len() {
            let page = (i < info.pages.len()).then_some(i);
            let doc = photocraft_io::import_tiff_page(name, &bytes, page)
                .unwrap_or_else(|err| panic!("{name} {page:?}: {err:?}"))
                .document;
            let image = photocraft_compose::render(&doc, doc.bounds());
            let mut out = Vec::new();
            for p in &image.px {
                out.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
                out.push((p[3] * 255.).round() as u8);
            }
            fs::write(dir.join(format!("{name}.{i}.rgba")), out).unwrap();
        }
    }
}
