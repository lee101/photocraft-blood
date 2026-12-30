// Runs inside a disposable checkout of the pinned PhotoCraft I/O crate.
use photocraft_color::BlendMode::*;
use photocraft_io::{ExportOptions, export, import};
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    for case in ["opaque", "shaped", "unshaped"] {
        let input = fs::read(folder.join(format!("{case}.psd"))).unwrap();
        let mut doc = import("fill.psd", &input).unwrap().document;
        assert_eq!(doc.layers.len(), 2);
        let top = doc.layers.iter().position(|l| l.name == "Overlay").unwrap();
        assert_eq!(
            doc.layers[top].advanced.transparency_shapes,
            case != "unshaped"
        );
        assert_eq!(doc.layers[top].blend, HardMix);
        assert_eq!(doc.layers[top].fill_opacity, 128.0 / 255.0);
        assert_eq!(doc.layers[top].opacity, 1.0);
        for (id, mode) in [
            (8, ColorDodge),
            (9, ColorBurn),
            (10, LinearDodge),
            (11, LinearBurn),
            (12, Difference),
            (14, VividLight),
            (15, LinearLight),
            (17, HardMix),
        ] {
            doc.layers[top].blend = mode;
            for pct in [1, 50, 99] {
                doc.layers[top].fill_opacity = ((pct * 255 + 50) / 100) as f32 / 255.0;
                let mut out = Vec::new();
                photocraft_compose::render_bands(&doc, doc.bounds(), 0, |band| -> Result<(), ()> {
                    for p in &band.px {
                        assert_eq!(p[3], 1.0);
                        out.extend(p[..3].iter().map(|v| (v * 255.).round() as u8));
                    }
                    Ok(())
                })
                .unwrap();
                assert_eq!(out.len(), 256 * 256 * 3);
                fs::write(folder.join(format!("{case}-{id}-{pct}.rgb")), out).unwrap();
            }
        }
        if case != "unshaped" {
            continue;
        }
        doc.layers[top].fill_opacity = 73.0 / 255.0;
        let reply = export(&doc, "psd", &ExportOptions::default()).unwrap();
        assert!(reply.warnings.is_empty(), "{:?}", reply.warnings);
        fs::write(folder.join("reply.psd"), reply.bytes).unwrap();
    }
}
