use photocraft_engine_core::{session, Session};
use photocraft_io::{export, import, ExportOptions};
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<String> =
        serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    let open = |name: &str| {
        let data = fs::read(dir.join(format!("{name}.psd"))).unwrap();
        let mut s = session();
        s.add_document(import("input.psd", &data).unwrap().document, None);
        s
    };
    let render = |s: &Session, tag: &str| {
        let d = &s.active().unwrap().doc;
        let image = photocraft_compose::render(d, d.bounds());
        let mut bytes = Vec::new();
        for p in &image.px {
            bytes.extend(p[..3].iter().map(|v| (v * p[3] * 255.).round() as u8));
            bytes.push((p[3] * 255.).round() as u8);
        }
        fs::write(dir.join(format!("{tag}.rgba")), bytes).unwrap();
    };
    for (i, src) in cases.into_iter().enumerate() {
        println!("case {i}");
        let mut s = open(&src);
        let id = s.active().unwrap().active_layer.unwrap();
        s.execute(
            "select.rect",
            json!({"x":25,"y":30,"width":120,"height":145}),
        )
        .unwrap();
        let work = s.execute("type.createWorkPath", json!({})).unwrap();
        assert!(s.active().unwrap().doc.selection.is_none());
        let mut shape = s.execute("type.convertToShape", json!({})).unwrap();
        assert_eq!(shape["layer"], id.0);
        assert_eq!(shape["layers"], json!([id.0]));
        shape.as_object_mut().unwrap().remove("layer");
        shape.as_object_mut().unwrap().remove("layers");
        let reply = json!([work, shape]);
        fs::write(dir.join(format!("{i}.reply")), reply.to_string()).unwrap();
        render(&s, &format!("{i}.live"));
        let psd = export(&s.active().unwrap().doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(dir.join(format!("{i}.ref.psd")), psd.bytes).unwrap();
        let mut other = open(&i.to_string());
        for (session, tag) in [(&mut s, "edit"), (&mut other, "blood")] {
            session
                .execute("shape.edit", json!({"fill":"#e25919","move":[3,-4]}))
                .unwrap();
            render(session, &format!("{i}.{tag}"));
        }
    }
}
