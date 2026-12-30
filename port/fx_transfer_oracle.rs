use photocraft_doc::LayerContent;
use photocraft_engine_core::{Session, session};
use photocraft_io::{ExportOptions, export, import};
use serde_json::{Value, json};
use std::{env, fs, path::PathBuf};

fn ids(s: &Session) -> Vec<u64> {
    s.active().unwrap().doc.layers.iter().rev()
        .filter(|l| matches!(l.content, LayerContent::Smart(_)))
        .map(|l| l.id.0).collect()
}

fn stacks(s: &Session) -> Vec<Value> {
    let d = &s.active().unwrap().doc;
    d.layers.iter().filter_map(|l| {
        let LayerContent::Smart(sm) = &l.content else { return None };
        let mut plane = Vec::new();
        let mut enabled = true;
        if let Some(mask) = &sm.filter_mask {
            enabled = mask.enabled;
            mask.values_into(d.bounds(), &mut plane);
        }
        let mask: Vec<u8> = plane.iter().map(|v| (255.0 * v).round() as u8).collect();
        Some(json!({"filters":sm.smart_filters,"enabled":sm.filters_enabled || sm.smart_filters.is_empty(),
                    "mask":mask,"mask_enabled":enabled}))
    }).collect()
}

fn main() {
    let dir = PathBuf::from(env::args().nth(1).unwrap());
    let cases: Vec<(String, Value)> = serde_json::from_slice(&fs::read(dir.join("cases.json")).unwrap()).unwrap();
    let open = |name: &str| {
        let data = fs::read(dir.join(format!("{name}.psd"))).unwrap();
        let mut s = session();
        if dir.join("map.png").exists() {
            let map = fs::read(dir.join("map.png")).unwrap();
            s.add_document(import("map.png", &map).unwrap().document, None);
        }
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
    if dir.join("invalid.json").exists() {
        let invalid: Vec<Value> = serde_json::from_slice(&fs::read(dir.join("invalid.json")).unwrap()).unwrap();
        let mut s = open("object");
        let before = stacks(&s);
        for mut step in invalid {
            let op = step.as_object_mut().unwrap().remove("op").unwrap();
            assert!(s.execute(op.as_str().unwrap(),step).is_err());
            assert_eq!(stacks(&s),before);
        }
    }
    for (i,(src,mut cmd)) in cases.into_iter().enumerate() {
        let mut s = open(&src);
        let layers = ids(&s);
        if let Some(Value::Array(steps)) = cmd.get("steps") {
            let mut replies = Vec::new();
            let active = s.active().unwrap().active_layer.unwrap().0;
            for mut step in steps.clone() {
                let op = step.as_object_mut().unwrap().remove("op").unwrap();
                if op == "select.rect" {
                    assert_eq!(s.execute("select.rect",step).unwrap(),Value::Null);
                    continue;
                }
                if op == "select_rect" {
                    let x = step["x0"].as_i64().unwrap();
                    let y = step["y0"].as_i64().unwrap();
                    s.execute("select.rect",json!({"x":x,"y":y,
                        "width":step["x1"].as_i64().unwrap()-x+1,
                        "height":step["y1"].as_i64().unwrap()-y+1})).unwrap();
                    continue;
                }
                // OpenShop snapshots a selected map file into the PSD. Compare
                // with PhotoCraft's open-document (embedded map) workflow.
                if dir.join("map.png").exists() {
                    let p = if op == "layer.smartFilter.setParams" { &mut step["params"] } else { &mut step };
                    if p["mapPath"] == "map.png" {
                        if layers.is_empty() {
                            p["mapPath"] = json!(dir.join("map.png"));
                        } else {
                            p.as_object_mut().unwrap().remove("mapPath");
                            p["mapDocument"] = json!(0);
                        }
                    } else if p["mapDocument"] == 0 {
                        p["mapDocument"] = json!(1);
                    }
                }
                if op == "filter.filterGallery" && step["list"] == true {
                    replies.push(s.execute("filter.filterGallery",step).unwrap());
                    continue;
                }
                let mut reply = s.execute(op.as_str().unwrap(),step).unwrap();
                assert_eq!(reply["layer"],active);
                reply.as_object_mut().unwrap().remove("layer");
                replies.push(reply);
            }
            fs::write(dir.join(format!("{i}.reply")),json!(replies).to_string()).unwrap();
        } else if let Some(op) = cmd.as_object_mut().unwrap().remove("op") {
            let id = layers[cmd["layer"].as_u64().unwrap() as usize - 1];
            cmd["layer"] = json!(id);
            let reply = s.execute(op.as_str().unwrap(),cmd.clone()).unwrap();
            assert_eq!(reply,json!({"layer":id}));
        } else {
            for key in ["from","to"] {
                cmd[key] = json!(layers[cmd[key].as_u64().unwrap() as usize - 1]);
            }
            let reply = s.execute("layer.smartFilter.transfer",cmd.clone()).unwrap();
            assert_eq!(reply,json!({"from":cmd["from"],"to":cmd["to"]}));
        }
        render(&s,&format!("{i}.live"));
        let psd = export(&s.active().unwrap().doc,"psd",&ExportOptions::default()).unwrap();
        let round = stacks(&s).iter().any(|layer| layer["filters"].as_array().is_some_and(|items| {
            items.iter().any(|item| item["params"]["preserve"] == "roundness")
        }));
        let private_stage = psd.warnings.iter().any(|w| w.contains("filter.filterGallery") || w.contains("filter.render.lightingEffects") || w.contains("filter.other.colorToAlpha") || w.contains("filter.noise.reduceNoise") || w.contains("filter.render.relight") || w.contains("filter.stylize.oilPaint") || w.contains("filter.video.deInterlace") || w.contains("filter.other.custom") || w.contains("filter.other.hsbHsl"));
        if !layers.is_empty() && (round || private_stage || cmd["steps"].as_array().is_some_and(|steps|
            steps.iter().any(|step| step["op"] == "filter.distort.shear" || step["op"] == "filter.blur.shapeBlur" || step["op"] == "filter.blur.lensBlur"
                || step["op"].as_str().is_some_and(|op| op.starts_with("filter.blurGallery."))))) {
            assert!(private_stage || psd.warnings.iter().any(|w| w.contains("roundness") || w.contains("filter.other.maximum") || w.contains("filter.other.minimum") || w.contains("filter.distort.shear") || w.contains("filter.blur.shapeBlur") || w.contains("filter.blur.lensBlur") || w.contains("filter.blurGallery.")));
            for id in ids(&s) {
                s.execute("layer.smartObjects.setInterpolation",json!({"layer":id,"interpolation":"bicubic"})).unwrap();
            }
            render(&s,&format!("{i}.retained"));
        }
        fs::write(dir.join(format!("{i}.ref.psd")),psd.bytes).unwrap();
        for suffix in ["",".ref"] {
            let mut other = open(&format!("{i}{suffix}"));
            let expected = if cmd.get("steps").is_some() { stacks(&open(&format!("{i}.ref"))) } else { stacks(&s) };
            assert_eq!(expected, stacks(&other), "case {i}{suffix}");
            render(&other,&format!("{i}{suffix}.cache"));
            for id in ids(&other) {
                other.execute("layer.smartObjects.setInterpolation",json!({"layer":id,"interpolation":"bicubic"})).unwrap();
            }
            render(&other,&format!("{i}{suffix}.edit"));
        }
    }
}
