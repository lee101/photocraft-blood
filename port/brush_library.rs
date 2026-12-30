use photocraft_paint::{presets, BrushSettings};
use serde_json::json;

fn main() {
    let brushes: Vec<_> = presets::builtin().into_iter().map(|p| {
        json!({"name": p.name, "group": p.group, "brush": p.brush,
               "size": p.captures.size, "tool": p.captures.tool_settings})
    }).collect();
    println!("{}", json!([BrushSettings::default(), brushes]));
}
