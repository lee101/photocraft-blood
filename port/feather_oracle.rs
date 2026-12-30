use photocraft_io::{ExportOptions, export, import};
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let read = |name: &str| {
        let data = fs::read(folder.join(format!("{name}.psd"))).unwrap();
        import("mask.psd", &data).unwrap().document
    };
    let doc = read("input");
    let id = doc.layers[0].id.0;
    let mut s = photocraft_engine_core::session();
    s.add_document(doc, None);
    let snapshot = |s: &photocraft_engine_core::Session, name: &str| {
        let doc = &s.active().unwrap().doc;
        let image = photocraft_compose::render(doc, doc.bounds());
        let alpha: Vec<u8> = image
            .px
            .iter()
            .map(|p| (p[3] * 255.).round() as u8)
            .collect();
        fs::write(folder.join(format!("{name}.alpha")), alpha).unwrap();
    };
    for (i, (density, feather)) in [
        (0., 0.),
        (37.5, 0.),
        (100., 0.25),
        (100., 1.),
        (100., 3.5),
        (80., 17.25),
        (100., 128.),
        (100., 1000.),
    ]
    .into_iter()
    .enumerate()
    {
        let editor = read(&i.to_string());
        let mask = editor.layers[0].mask.as_ref().unwrap();
        assert_eq!(mask.feather, feather as f32);
        assert!((mask.density * 100. - density as f32).abs() < 0.2);
        s.execute(
            "layer.layerMask.edit",
            json!({"layer":id, "density":density, "feather":feather}),
        )
        .unwrap();
        snapshot(&s, &i.to_string());
    }
    s.execute(
        "layer.layerMask.edit",
        json!({"layer":id,"density":40,"feather":9.25}),
    )
    .unwrap();
    let out = export(&s.active().unwrap().doc, "psd", &ExportOptions::default()).unwrap();
    assert!(out.warnings.is_empty(), "{:?}", out.warnings);
    fs::write(folder.join("reply.psd"), out.bytes).unwrap();
    s.execute(
        "layer.layerMask.edit",
        json!({"layer":id,"density":62,"feather":2.5}),
    )
    .unwrap();
    s.execute(
        "layer.layerMask.enabled",
        json!({"layer":id,"enabled":false}),
    )
    .unwrap();
    s.execute("layer.layerMask.apply", json!({"layer":id}))
        .unwrap();
    snapshot(&s, "baked");
    let doc = read("fractional");
    let id = doc.layers[0].id.0;
    s.add_document(doc, None);
    s.execute(
        "layer.layerMask.edit",
        json!({"layer":id,"density":48.3,"feather":3.25}),
    )
    .unwrap();
    snapshot(&s, "partial");
    s.execute("layer.layerMask.apply", json!({"layer":id}))
        .unwrap();
    snapshot(&s, "partial-apply");
}
