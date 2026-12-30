use photocraft_codecs::{EncodeOptions, TiffCompression};
use photocraft_io::{export, import, ExportOptions};
use serde_json::Value;
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, String, Vec<Value>, bool, bool, bool)> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    for (i, (name, mode, commands, layers, big, alpha)) in cases.into_iter().enumerate() {
        let mut s = photocraft_engine_paint::session();
        let doc = import(&name, &fs::read(dir.join(&name)).unwrap())
            .unwrap_or_else(|err| panic!("{i} {name}: {err:?}"))
            .document;
        assert_eq!(format!("{:?}", doc.mode), mode, "{i}");
        s.add_document(doc, None);
        for mut cmd in commands {
            let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
            let op = match op.as_str().unwrap() {
                "add_layer" => "layer.new.layer",
                x => x,
            };
            s.execute(op, cmd)
                .unwrap_or_else(|e| panic!("{i} {op}: {e}"));
        }
        let d = &s.active().unwrap().doc;
        let opts = ExportOptions {
            tiff_layers: layers,
            tiff_transparency: Some(alpha),
            encode: EncodeOptions {
                tiff_bigtiff: big,
                tiff_compression: TiffCompression::Deflate,
                ..Default::default()
            },
            ..Default::default()
        };
        for ext in ["tif", "psd"] {
            let file = export(d, ext, &opts).unwrap_or_else(|e| panic!("{i} {ext}: {e}"));
            fs::write(dir.join(format!("{i}.ref.{ext}")), file.bytes).unwrap();
        }
        let image = photocraft_compose::render(d, d.bounds());
        let mut expected = Vec::new();
        for p in &image.px {
            expected.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
            expected.push((p[3] * 255.).round() as u8);
        }
        fs::write(dir.join(format!("{i}.rgba")), expected).unwrap();
        let straight: Vec<u8> = image
            .px
            .iter()
            .flat_map(|p| p.iter().map(|v| (v * 255.).round() as u8))
            .collect();
        fs::write(dir.join(format!("{i}.straight")), straight).unwrap();
        for ext in ["tif", "psd"] {
            let blood = fs::read(dir.join(format!("{i}.blood.{ext}"))).unwrap();
            let mut back = import(&format!("back.{ext}"), &blood)
                .unwrap_or_else(|e| panic!("{i} {ext}: {e}"))
                .document;
            back.metadata.psd_merged = None;
            assert_eq!(
                format!("{:?}", back.mode),
                if ext == "psd" { &mode } else { "Grayscale" },
                "{i} {ext}"
            );
            assert_eq!(
                back.layers.len(),
                if layers || ext == "psd" {
                    d.layers.len()
                } else {
                    1
                },
                "{i} {ext}"
            );
            assert_eq!(back.channels.len(), d.channels.len(), "{i} {ext}");
            for (a, b) in back.channels.iter().zip(&d.channels) {
                assert_eq!(a.name, b.name);
                assert!(
                    a.surface.read_region(d.bounds()) == b.surface.read_region(d.bounds()),
                    "{i} {ext}"
                );
            }
            if layers || alpha || ext == "psd" {
                let rendered = photocraft_compose::render(&back, back.bounds());
                assert_eq!(image.px.len(), rendered.px.len());
                for (k, (a, b)) in image.px.iter().zip(&rendered.px).enumerate() {
                    let delta = (a[0] * a[3] - b[0] * b[3]).abs().max((a[3] - b[3]).abs());
                    assert!(delta < 0.004, "{i} {ext} pixel {k}: {a:?} {b:?}");
                }
            }
            if ext == "tif" {
                let reference = fs::read(dir.join(format!("{i}.ref.tif"))).unwrap();
                let info = photocraft_codecs::tiff_info(&blood).unwrap();
                let target = photocraft_codecs::tiff_info(&reference).unwrap();
                assert_eq!(
                    info.pages[0].photometric, target.pages[0].photometric,
                    "{i}"
                );
                assert_eq!(
                    info.pages[0].extra_samples, target.pages[0].extra_samples,
                    "{i}"
                );
            }
        }
    }
}
