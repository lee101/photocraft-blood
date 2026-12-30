// Built as an example in a disposable checkout of PhotoCraft, not in the editor.
use craft_psd::{PsdFile, filter_effects::FilterEffects};
use photocraft_color::BlendMode;
use photocraft_doc::{LayerContent, SmartSource};
use photocraft_io::{ExportOptions, export, import, smart_map};
use std::{env, fs, path::Path};

fn main() {
    let arg = env::args().nth(1).unwrap();
    let folder = Path::new(&arg);
    let source = fs::read(folder.join("source.png")).unwrap();
    let input = fs::read(folder.join("fx.psd")).unwrap();
    let file = PsdFile::from_bytes(&input).unwrap();
    file.validate().unwrap();
    let layer = file.layers().iter().find(|l| l.smart_object().is_some()).unwrap();
    let placed = smart_map::parse_sold(&layer.block(b"SoLd").unwrap().data).unwrap();
    let block = file.global_blocks.iter().find(|b| b.key == *b"FEid").unwrap();
    let effects = FilterEffects::parse(&block.data).unwrap();
    let cache = &effects.items[0];
    assert_eq!(cache.id, placed.placed);
    let (_, mask) = cache.decoded_mask().unwrap();
    assert_eq!((mask[0], mask[64*10+10]), (0, 255));
    for (slot, expected) in [(0, 34), (1, 68), (2, 102), (25, 255)] {
        let plane = cache.slots[slot].as_ref().unwrap().decode(64, 48, 8).unwrap();
        assert!(plane.iter().all(|&v| v == expected));
    }
    let commands = [
        "filter.blur.gaussianBlur", "image.adjustments.invert", "filter.blur.boxBlur",
        "filter.blur.motionBlur", "filter.sharpen.sharpen", "filter.sharpen.unsharpMask",
        "filter.stylize.emboss", "filter.stylize.findEdges", "filter.pixelate.mosaic",
        "filter.noise.addNoise", "filter.noise.median", "filter.stylize.solarize", "filter.other.highPass",
    ];
    let mut doc = import("fx.psd", &input).unwrap().document;
    let bounds = doc.bounds();
    let obj = doc.layers.iter_mut().find_map(|l| match &mut l.content {
        LayerContent::Smart(sm) => Some(sm),
        _ => None,
    }).expect("PhotoCraft lost the smart object");
    assert_eq!(obj.smart_filters.iter().map(|f| f.command.as_str()).collect::<Vec<_>>(), commands);
    assert_eq!(obj.smart_filters[0].params["radius"].as_f64(), Some(3.));
    assert!(obj.smart_filters[1].visible);
    assert_eq!(obj.smart_filters[1].blend, BlendMode::Screen);
    assert!((obj.smart_filters[1].opacity - 0.65).abs() < 0.0001);
    let mut coverage = Vec::new();
    obj.filter_mask.as_ref().unwrap().values_into(bounds, &mut coverage);
    assert_eq!((coverage[0], coverage[64*10+10]), (0., 1.));
    let SmartSource::Linked { path } = &obj.source else { panic!("missing PSD UUID") };
    assert_eq!(path, &placed.idnt);
    let (_, bytes) = photocraft_io::linked::embedded_payload(&doc.metadata, path).unwrap();
    assert_eq!(bytes, source.as_slice());
    println!("PhotoCraft imported 13 named filters, opacity, blend, source and mask; FEid RGBA verified");
    let first = &mut obj.smart_filters[0];
    first.visible = false;
    first.opacity = 0.4;
    first.blend = BlendMode::Multiply;
    let out = export(&doc, "psd", &ExportOptions::default()).unwrap();
    println!("PhotoCraft export warnings: {:?}", out.warnings);
    fs::write(folder.join("reply.psd"), &out.bytes).unwrap();
    let check = PsdFile::from_bytes(&out.bytes).unwrap();
    let returned = check.layers().iter().find(|l| l.smart_object().is_some()).unwrap();
    let stack = smart_map::parse_sold(&returned.block(b"SoLd").unwrap().data).unwrap().stack.unwrap();
    assert_eq!(stack.filters.len(), commands.len());
    assert!(!stack.filters[0].visible);
}
