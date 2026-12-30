// Cross-check the actual craft-psd version in PhotoCraft's Cargo.lock.
use craft_psd::{Compression, GroupSpec, LayerSpec, PixelData, PsdBuilder, PsdFile};
use std::{fs, process::Command};

fn main() {
    let editor = std::env::args_os().nth(1).expect("editor binary");
    verify_type(&editor);
    verify_smart(&editor);
    let methods = [
        Compression::Raw,
        Compression::Rle,
        Compression::Zip,
        Compression::ZipPrediction,
    ];
    for (i, method) in methods.into_iter().enumerate() {
        let mut doc = PsdBuilder::new(17, 9).compression(method);
        let bottom = [22, 77, 99, 255];
        let top = [200, 42, 0, 255];
        doc.push_layer(LayerSpec::new(
            "Base",
            0,
            0,
            17,
            9,
            PixelData::Rgba8(bottom.repeat(153)),
        ));
        doc.begin_group(GroupSpec::new("Pass"));
        doc.push_layer(LayerSpec::new(
            "Spot",
            6,
            2,
            4,
            3,
            PixelData::Rgba8(top.repeat(12)),
        ));
        doc.end_group().unwrap();
        let mut expected = bottom.repeat(153);
        for y in 2..5 {
            for x in 6..10 {
                let offset = 4 * (17 * y + x);
                expected[offset..offset + 4].copy_from_slice(&top);
            }
        }
        doc.composite(PixelData::Rgba8(expected.clone()));
        fs::write(format!("case{i}.psd"), doc.to_bytes().unwrap()).unwrap();
        let script = format!(
            r#"{{"commands":[{{"op":"open","path":"case{i}.psd"}},{{"op":"save","path":"result.psd"}}]}}"#
        );
        fs::write("script.json", script).unwrap();
        let status = Command::new(&editor)
            .args(["--script", "script.json"])
            .status()
            .unwrap();
        assert!(status.success(), "OpenShop could not import {method:?}");
        let bytes = fs::read("result.psd").unwrap();
        let file = PsdFile::from_bytes(&bytes).unwrap();
        file.validate().unwrap();
        assert_eq!(file.layer_tree().len(), 2);
        assert_eq!(file.layers()[0].name(), "Base");
        assert_eq!(file.layers()[2].name(), "Spot");
        assert_eq!(file.layers()[3].name(), "Pass");
        assert_eq!(file.composite_rgba8().unwrap().data, expected);
        assert_eq!(file.to_bytes().unwrap(), bytes);
        let src = PsdFile::from_bytes(&fs::read(format!("case{i}.psd")).unwrap()).unwrap();
        verify_tiff(&src, &editor, &expected);
        println!(
            "{method:?}: TIFF both byte orders + PSD: layer order, group, merged pixels and re-encoding OK"
        );
    }
}

fn verify_tiff(src: &PsdFile, editor: &std::ffi::OsStr, expected: &[u8]) {
    use craft_psd::tiff::{ByteOrder, ImageSourceData};
    use craft_tiff::{ByteOrder as Order, IfdBuilder, ImageData, Tiff, TiffWriter, Value};
    for (order, block_order) in [
        (Order::Little, ByteOrder::Little),
        (Order::Big, ByteOrder::Big),
    ] {
        let block = ImageSourceData::for_tiff(&mut src.clone(), true)
            .to_bytes(block_order)
            .unwrap()
            .0;
        let mut page = IfdBuilder::new();
        for (tag, v) in [
            (256, 17),
            (257, 9),
            (259, 1),
            (262, 2),
            (277, 4),
            (284, 1),
            (338, 2),
        ] {
            page.set(tag, Value::Short(vec![v]));
        }
        page.set(258, Value::Short(vec![8; 4]));
        page.set(37724, Value::Undefined(block));
        // A deliberately blank preview makes accidental flattening detectable.
        page.set_image(ImageData::Strips {
            rows_per_strip: 9,
            strips: vec![vec![0; expected.len()]],
        });
        fs::write(
            "input.tif",
            TiffWriter::new(order, false).write(&[page]).unwrap(),
        )
        .unwrap();
        fs::write("tiff.json", r#"{"commands":[{"op":"open","path":"input.tif"},{"op":"save","path":"layers.tiff","tiff_layers":true},{"op":"open","path":"layers.tiff"},{"op":"save","path":"flat.tif"}]}"#).unwrap();
        assert!(
            Command::new(editor)
                .args(["--script", "tiff.json"])
                .status()
                .unwrap()
                .success(),
            "{order:?}"
        );
        for (name, layered) in [("layers.tiff", true), ("flat.tif", false)] {
            let bytes = fs::read(name).unwrap();
            let t = Tiff::parse(&bytes).unwrap();
            let page = &t.ifds[0];
            let pos = page.u32(273).unwrap() as usize;
            assert_eq!(page.u32(279).unwrap() as usize, expected.len());
            assert_eq!(&bytes[pos..pos + expected.len()], expected);
            assert_eq!(page.contains(37724), layered);
            if layered {
                let (isd, warnings) =
                    ImageSourceData::from_bytes(page.bytes(37724).unwrap()).unwrap();
                assert!(warnings.is_empty(), "{warnings:?}");
                let info = isd.layer_info.unwrap();
                assert!(info.merged_alpha);
                assert_eq!(info.layers.len(), 4);
                assert_eq!(info.layers[0].name(), "Base");
                assert_eq!(info.layers[2].name(), "Spot");
                assert_eq!(info.layers[3].name(), "Pass");
            }
        }
    }
}

fn verify_type(editor: &std::ffi::OsStr) {
    fs::write("type.json", r#"{"width":512,"height":240,"commands":[
        {"op":"type.create","text":"Café (déjà)\nПривет","size":48,"x":32,"y":63,"font":"Inter-SemiBold","italic":true,"tracking":20,"color":4294901760},
        {"op":"type.create","box":[24,150,460,72],"text":"OpenShop Blood","size":38,"align":"center","font":"JetBrainsMono-Regular","color":4288842776},
        {"op":"save","path":"type.psd"}
    ]}"#).unwrap();
    assert!(Command::new(editor).args(["--script", "type.json"]).status().unwrap().success());
    let file = PsdFile::from_bytes(&fs::read("type.psd").unwrap()).unwrap();
    file.validate().unwrap();
    let point = file.layers()[1].type_layer().unwrap();
    assert_eq!(point.text, "Café (déjà)\nПривет");
    assert_eq!(point.transform, [1., 0., 0., 1., 32., 63.]);
    assert_eq!(point.style.font.as_deref(), Some("Inter-SemiBold"));
    assert_eq!(point.style.color, Some([1., 0., 0.]));
    assert_eq!(point.style.size, Some(48.));
    assert_eq!(point.style.tracking, Some(20.));
    assert!(point.style.faux_italic && !point.style.box_text);
    let paragraph = file.layers()[2].type_layer().unwrap();
    assert_eq!(paragraph.text, "OpenShop Blood");
    assert!(paragraph.style.box_text);
    assert_eq!(paragraph.style.justification, Some(2));
    assert_eq!(paragraph.style.font.as_deref(), Some("JetBrainsMono-Regular"));
    println!("craft-psd: point and paragraph type verified");
}

fn verify_smart(editor: &std::ffi::OsStr) {
    use craft_psd::smart::{PlacedLayerOptions, SmartObject, encode_embedded_file};
    use craft_psd::tagged::TaggedBlock;

    let run = |commands: &str| {
        fs::write("smart.json", commands).unwrap();
        assert!(Command::new(editor).args(["--script", "smart.json"]).status().unwrap().success());
    };
    // Embed the actual layered PSD generated by verify_type; never settle for a PNG preview.
    run(r#"{"width":320,"height":200,"commands":[
        {"op":"smart.place","path":"type.psd","quad":[10,14,210,20,180,190,12,150]},
        {"op":"smart.duplicate"},
        {"op":"smart.transform","quad":[100,0,300,0,300,80,100,80]},
        {"op":"smart.newViaCopy"},
        {"op":"save","path":"smart.psd"}
    ]}"#);
    let bytes = fs::read("type.psd").unwrap();
    let mut file = PsdFile::from_bytes(&fs::read("smart.psd").unwrap()).unwrap();
    file.validate().unwrap();
    assert_eq!(file.linked_files().unwrap().len(), 2);
    let first = file.layers()[1].smart_object().unwrap();
    let second = file.layers()[2].smart_object().unwrap();
    let third = file.layers()[3].smart_object().unwrap();
    assert_eq!(first.uuid, second.uuid);
    assert_ne!(first.uuid, third.uuid);
    assert_eq!(first.size, Some([512., 240.]));
    assert_eq!(first.quad, [[10., 14.], [210., 20.], [180., 190.], [12., 150.]]);
    assert_ne!(first.quad, second.quad);
    for (i, obj) in [first, second, third].iter().enumerate() {
        let layer = &file.layers()[i + 1];
        let data = |key| &layer.blocks.iter().find(|b| b.key == key).unwrap().data;
        assert_eq!(SmartObject::from_placed_layer_data(data(*b"SoLd")).unwrap().quad, obj.quad);
        assert_eq!(SmartObject::from_placed_layer(data(*b"PlLd")).unwrap().quad, obj.quad);
        assert_eq!(file.linked_data(&obj.uuid).unwrap().unwrap().as_ref(), bytes.as_slice());
    }

    // Replace all three record types with the upstream library's own encoding.
    let mut links = Vec::new();
    for (i, layer) in file.layers_mut().iter_mut().enumerate().skip(1) {
        let obj = layer.smart_object().unwrap();
        if i != 2 {
            links.extend(encode_embedded_file(&obj.uuid, "nested.psd", &bytes));
        }
        let opts = PlacedLayerOptions { placed: &format!("instance-{i}"), resolution: 72., filter_fx: None, template: None };
        for block in &mut layer.blocks {
            match &block.key {
                b"PlLd" => block.data = obj.to_placed_layer(),
                b"SoLd" => block.data = obj.to_placed_layer_data(&opts),
                _ => {}
            }
        }
    }
    file.global_blocks = vec![TaggedBlock::new(*b"lnk2", links)];
    fs::write("craft.psd", file.to_bytes().unwrap()).unwrap();
    run(r#"{"commands":[{"op":"open","path":"craft.psd"},{"op":"select_layer","value":1},
        {"op":"smart.export","path":"source.psd"},{"op":"save","path":"returned.psd"}]}"#);
    assert_eq!(fs::read("source.psd").unwrap(), bytes);
    let returned = PsdFile::from_bytes(&fs::read("returned.psd").unwrap()).unwrap();
    returned.validate().unwrap();
    assert_eq!(returned.layers()[1].smart_object().unwrap().quad, file.layers()[1].smart_object().unwrap().quad);
    assert_eq!(returned.linked_files().unwrap().len(), 2);
    println!("craft-psd: both directions, embedded PSD source, placement quads and shared copies verified");
}
