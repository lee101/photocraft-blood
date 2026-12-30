// Built in a disposable, pinned PhotoCraft checkout by check_knockout.py.
use photocraft_doc::Knockout;
use photocraft_io::{ExportOptions, export, import};
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    for case in [
        "transparent",
        "protected",
        "paint",
        "shapeless",
        "pass",
        "isolated",
        "clips",
        "separate",
        "folder",
        "nested",
    ] {
        for (label, kind) in [("shallow", Knockout::Shallow), ("deep", Knockout::Deep)] {
            let name = format!("{case}-{label}");
            let data = fs::read(folder.join(format!("{name}.psd"))).unwrap();
            let mut doc = import("layers.psd", &data).unwrap().document;
            assert_eq!(
                doc.layers[0].has_background_traits(),
                case != "transparent",
                "{case}"
            );
            let target = if matches!(case, "folder" | "nested") {
                "Folder"
            } else {
                "Shape"
            };
            let layer = doc
                .walk()
                .into_iter()
                .find(|(_, _, l)| l.name == target)
                .unwrap()
                .2;
            assert_eq!(layer.advanced.knockout, kind);
            assert_eq!(layer.clipped, case == "clips" || case == "separate");
            let mut rgba = Vec::new();
            photocraft_compose::render_bands(&doc, doc.bounds(), 0, |band| -> Result<(), ()> {
                for p in &band.px {
                    rgba.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
                    rgba.push((p[3] * 255.).round() as u8);
                }
                Ok(())
            })
            .unwrap();
            assert_eq!(rgba.len(), 256 * 256 * 4);
            fs::write(folder.join(format!("{name}.rgba")), rgba).unwrap();
            if name == "paint-deep" {
                doc.layers[2].advanced.knockout = Knockout::Shallow;
                doc.layers[2].fill_opacity = 0.2;
                let reply = export(&doc, "psd", &ExportOptions::default()).unwrap();
                assert!(reply.warnings.is_empty(), "{:?}", reply.warnings);
                fs::write(folder.join("reply.psd"), reply.bytes).unwrap();
            }
        }
    }
}
