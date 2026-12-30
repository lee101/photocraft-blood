use photocraft_codecs::{
    decode_tiff_page, tiff_info, DecodeOptions, EncodeOptions, TiffCompression, TiffPageKind,
};
use photocraft_io::{export, import, ExportOptions};
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, bool, bool, bool, bool, String)> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    let mut total = 0;
    for (i, (src, big, pyramid, layers, alpha, codec)) in cases.into_iter().enumerate() {
        let doc = import(&src, &fs::read(dir.join(&src)).unwrap())
            .unwrap()
            .document;
        let encode = EncodeOptions {
            tiff_compression: match codec.as_str() {
                "lzw" => TiffCompression::Lzw,
                "packbits" => TiffCompression::PackBits,
                "zip" => TiffCompression::Deflate,
                "none" => TiffCompression::None,
                _ => panic!(),
            },
            tiff_bigtiff: big,
            tiff_pyramid: pyramid,
            ..Default::default()
        };
        let options = ExportOptions {
            encode,
            tiff_layers: layers,
            tiff_transparency: Some(alpha),
            ..Default::default()
        };
        let reference = export(&doc, "ref.tif", &options).unwrap().bytes;
        fs::write(dir.join(format!("{i}.ref.tif")), &reference).unwrap();
        let blood = fs::read(dir.join(format!("{i}.blood.tif"))).unwrap();
        let expected = tiff_info(&reference).unwrap();
        let actual = tiff_info(&blood).unwrap();
        assert!(actual.complete && actual.big_tiff == big && actual.page_count() == 1);
        assert_eq!(actual.pages.len(), expected.pages.len(), "{i}");
        let reopened = import("blood.tif", &blood).unwrap().document;
        assert_eq!(
            reopened.layers.len(),
            if layers { doc.layers.len() } else { 1 },
            "layers {i}"
        );
        assert_eq!(reopened.channels.len(), doc.channels.len(), "channels {i}");
        for (a, b) in reopened.channels.iter().zip(doc.channels.iter()) {
            assert_eq!(a.name, b.name);
            assert!(a.surface.read_region(doc.bounds()) == b.surface.read_region(doc.bounds()));
        }
        for (j, (a, b)) in actual.pages.iter().zip(&expected.pages).enumerate() {
            assert_eq!(a.compression, b.compression, "{i}/{j}");
            assert_eq!(
                (
                    a.width,
                    a.height,
                    a.kind,
                    a.samples_per_pixel,
                    a.extra_samples.clone()
                ),
                (
                    b.width,
                    b.height,
                    b.kind,
                    b.samples_per_pixel,
                    b.extra_samples.clone()
                ),
                "{i}/{j}"
            );
            if j > 0 {
                assert_eq!(a.kind, TiffPageKind::ReducedResolution);
            }
            let opts = DecodeOptions::default();
            let want = decode_tiff_page(&reference, j, &opts).unwrap();
            let got = decode_tiff_page(&blood, j, &opts).unwrap();
            assert_eq!(got.layout(), want.layout());
            if let Some(k) = got.data().iter().zip(want.data()).position(|(x, y)| x != y) {
                panic!(
                    "{i}/{j} sample {k}: {} vs {}",
                    got.data()[k],
                    want.data()[k]
                );
            }
            assert_eq!(got.data().len(), want.data().len());
            fs::write(dir.join(format!("{i}.{j}.raw")), want.data()).unwrap();
            total += 1;
        }
    }
    println!("{total} exact TIFF images including reduced levels");
}
