use photocraft_codecs::{decode_tiff_page, DecodeOptions, EncodeOptions, TiffCompression};
use photocraft_io::{export, import, ExportOptions};
use serde_json::Value;
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, Vec<Value>, bool, bool, bool)> =
        serde_json::from_slice(&fs::read(dir.join("press.json")).unwrap()).unwrap();
    for (i, (name, commands, layers, big, alpha)) in cases.into_iter().enumerate() {
        let mut s = photocraft_engine_paint::session();
        let doc = import(&name, &fs::read(dir.join(&name)).unwrap())
            .unwrap_or_else(|e| panic!("{i} {name}: {e:?}"))
            .document;
        assert_eq!(format!("{:?}", doc.mode), "Cmyk", "{i}");
        s.add_document(doc, None);
        for mut cmd in commands {
            let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
            s.execute(op.as_str().unwrap(), cmd)
                .unwrap_or_else(|e| panic!("{i} {op}: {e}"));
        }
        let d = &s.active().unwrap().doc;
        let opts = ExportOptions {
            tiff_layers: layers,
            tiff_transparency: Some(alpha),
            encode: EncodeOptions {
                tiff_bigtiff: big,
                tiff_pyramid: true,
                tiff_compression: TiffCompression::Deflate,
                ..Default::default()
            },
            ..Default::default()
        };
        let reference = export(d, "tif", &opts).unwrap().bytes;
        fs::write(dir.join(format!("{i}.ref.tif")), &reference).unwrap();
        let blood = fs::read(dir.join(format!("{i}.blood.tif"))).unwrap();
        for (tag, file) in [("ref", &reference), ("blood", &blood)] {
            let decoded = decode_tiff_page(file, 0, &DecodeOptions::default()).unwrap();
            fs::write(dir.join(format!("{i}.{tag}.raw")), decoded.data()).unwrap();
            let info = photocraft_codecs::tiff_info(file).unwrap();
            assert_eq!(info.pages.len(), 2, "{i} {tag}");
            let half = decode_tiff_page(file, 1, &DecodeOptions::default()).unwrap();
            fs::write(dir.join(format!("{i}.{tag}.half")), half.data()).unwrap();
            let mut back = import("back.tif", file)
                .unwrap_or_else(|e| panic!("{i} {tag}: {e:?}"))
                .document;
            assert_eq!(back.mode, d.mode, "{i} {tag}");
            if layers {
                assert_eq!(back.layers.len(), d.layers.len(), "{i} {tag}");
                assert_eq!(back.channels.len(), d.channels.len(), "{i} {tag}");
                for (a, b) in back.channels.iter().zip(&d.channels) {
                    assert_eq!(a.name, b.name);
                    assert!(a.surface.read_region(d.bounds()) == b.surface.read_region(d.bounds()));
                }
            }
            back.metadata.psd_merged = None;
            let psd = export(&back, "psd", &opts).unwrap();
            fs::write(dir.join(format!("{i}.{tag}.back.psd")), psd.bytes).unwrap();
        }
        let psd = export(d, "psd", &opts).unwrap();
        fs::write(dir.join(format!("{i}.ref.psd")), psd.bytes).unwrap();
    }
}
