// PhotoCraft paint/replace_find_edges.rs. Only the excess over the local slope counts.
pub fn extra(before: f32, ahead: f32) -> f32 {
    let step = if ahead < 0.0 { 0.0 - ahead } else { ahead };
    let slope = if before < 0.0 { 0.0 - before } else { before };
    let delta = if before * ahead > 0.0 { step - slope } else { step };
    if delta > 5.01 / 255.0 { return delta; }
    0.0
}

pub fn edge_weight(distance: f32, tol: f32, full: f32) -> f32 {
    if distance > tol { return 0.0; }
    if distance <= full { return 1.0; }
    1.0 - (distance - full) / (tol - full)
}
