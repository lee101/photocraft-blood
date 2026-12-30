use photocraft_engine_core::{Session, session};
use photocraft_io::{ExportOptions, export, import};
use serde_json::{Value, json};
use std::{env, fs, path::PathBuf};

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, Value)> =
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
    let replace = |s: &mut Session| {
        s.execute(
            "layer.smartObjects.replaceContents",
            json!({"path": dir.join("new.png")}),
        )
        .unwrap();
    };
    for (i, (src, mut cmd)) in cases.into_iter().enumerate() {
        println!("case {i}");
        let mut s = open(&src);
        let after = cmd.as_object_mut().unwrap().remove("after");
        if let Some(Value::Array(steps)) = cmd.as_object_mut().unwrap().remove("before") {
            for mut step in steps {
                let key = step.as_object_mut().unwrap().remove("op").unwrap();
                s.execute(key.as_str().unwrap(), step).unwrap();
            }
        }
        let op = cmd.as_object_mut().unwrap().remove("op").unwrap();
        let mut reply = s.execute(op.as_str().unwrap(), cmd).unwrap();
        if let Some(Value::Array(steps)) = after {
            for mut step in steps {
                let key = step.as_object_mut().unwrap().remove("op").unwrap();
                s.execute(key.as_str().unwrap(), step).unwrap();
            }
        }
        let state = s.active().unwrap();
        if !op.as_str().unwrap().starts_with("image.") {
            assert_eq!(reply["layer"], state.active_layer.unwrap().0);
            reply.as_object_mut().unwrap().remove("layer");
        }
        fs::write(dir.join(format!("{i}.reply")), reply.to_string()).unwrap();
        render(&s, &format!("{i}.live"));
        let psd = export(&state.doc, "psd", &ExportOptions::default()).unwrap();
        fs::write(dir.join(format!("{i}.ref.psd")), psd.bytes).unwrap();
        if op == "layer.smartObjects.setInterpolation" || op == "layer.smartObjects.resetTransform" {
            let mut reopened = open(&format!("{i}.ref"));
            render(&reopened, &format!("{i}.ref.cache"));
            replace(&mut reopened);
            render(&reopened, &format!("{i}.ref.new"));
        }
        replace(&mut s);
        render(&s, &format!("{i}.new"));
        let mut other = open(&i.to_string());
        render(&other, &format!("{i}.cache"));
        replace(&mut other);
        render(&other, &format!("{i}.blood"));
    }
}
