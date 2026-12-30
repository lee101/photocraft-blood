use photocraft_codecs::{decode_tiff_page, DecodeOptions, EncodeOptions, TiffCompression};
use photocraft_io::{export, import, ExportOptions};
use serde_json::Value;
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, Vec<Value>, bool, bool)> =
        serde_json::from_slice(&fs::read(dir.join("jobs.json")).unwrap()).unwrap();
    for (i, (name, commands, big, alpha)) in cases.into_iter().enumerate() {
        let mut session = photocraft_engine_paint::session();
        let doc = import(&name, &fs::read(dir.join(&name)).unwrap()).unwrap().document;
        assert_eq!(format!("{:?}", doc.mode), "Lab", "{i}");
        session.add_document(doc, None);
        for mut cmd in commands {
            let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
            session.execute(op.as_str().unwrap(), cmd).unwrap_or_else(|e| panic!("{i} {op}: {e}"));
        }
        let d = &session.active().unwrap().doc;
        let opts = ExportOptions {
            tiff_layers: false,
            tiff_transparency: Some(alpha),
            encode: EncodeOptions {
                tiff_bigtiff: big,
                tiff_pyramid: true,
                tiff_compression: TiffCompression::Deflate,
                ..Default::default()
            },
            ..Default::default()
        };
        for ext in ["psd", "tif"] {
            let reference = export(d, ext, &opts).unwrap().bytes;
            fs::write(dir.join(format!("{i}.ref.{ext}")), &reference).unwrap();
            let blood = fs::read(dir.join(format!("{i}.blood.{ext}"))).unwrap();
            if ext == "tif" {
                for (tag, file) in [("ref", &reference), ("blood", &blood)] {
                    let info = photocraft_codecs::tiff_info(file).unwrap();
                    assert_eq!(info.big_tiff, big);
                    assert_eq!(info.pages.len(), 2);
                    for j in 0..2 {
                        let image = decode_tiff_page(file, j, &DecodeOptions::default()).unwrap();
                        let expected = if alpha { "LabA" } else { "Lab" };
                        assert_eq!(format!("{:?}", image.layout()), expected, "{i}/{j} {tag}");
                        fs::write(dir.join(format!("{i}.{tag}.{j}.raw")), image.data()).unwrap();
                    }
                }
            }
            let mut back = import(&format!("back.{ext}"), &blood).unwrap().document;
            assert_eq!(back.mode, d.mode);
            assert_eq!(back.channels.len(), d.channels.len(), "{i} {ext}");
            for (a, b) in back.channels.iter().zip(&d.channels) {
                assert_eq!(a.name, b.name);
                assert!(a.surface.read_region(d.bounds()) == b.surface.read_region(d.bounds()));
            }
            back.metadata.psd_merged = None;
            let psd = export(&back, "psd", &opts).unwrap();
            fs::write(dir.join(format!("{i}.{ext}.back.psd")), psd.bytes).unwrap();
        }
    }
}
