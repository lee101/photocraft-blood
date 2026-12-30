// Runs in the pinned PhotoCraft I/O crate, not linked to the editor.
use photocraft_doc::BlendRange;
use photocraft_io::{ExportOptions, export, import};
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    for i in 0..10 {
        let name = format!("{i}.psd");
        let input = fs::read(folder.join(&name)).unwrap();
        let mut doc = import(&name, &input).unwrap().document;
        assert_eq!(doc.layers.len(), if i < 8 { 2 } else { 3 });
        let top = doc.layers.iter().position(|l| l.name == "Overlay").unwrap();
        if i < 8 {
            assert_eq!(doc.layers[top].excluded_channels, i);
            assert_eq!(doc.layers[top].blend_if.is_default(), i == 7);
        } else {
            assert!(doc.layers.iter().any(|l| l.name == "Clip" && l.clipped));
            assert_eq!(doc.layers[top].advanced.blend_clipped, i == 8);
        }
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
        fs::write(folder.join(format!("{i}.rgb")), out).unwrap();
        if i == 5 {
            let layer = &mut doc.layers[top];
            assert_eq!(layer.blend_if.get(1)[1].to_bytes(), [30, 64, 177, 201]);
            let mut blue = layer.blend_if.get(3);
            blue[1] = BlendRange::from_bytes([9, 25, 170, 200]);
            layer.blend_if.set(3, blue);
            layer.excluded_channels = 2;
            layer.advanced.blend_clipped = false;
            let reply = export(&doc, "psd", &ExportOptions::default()).unwrap();
            assert!(reply.warnings.is_empty(), "{:?}", reply.warnings);
            fs::write(folder.join("reply.psd"), reply.bytes).unwrap();
        }
    }
}
