// Fixed-point premultiplied mix from PhotoCraft compose/src/advanced.rs.
// Source and target are bytes; shape is 0..255 and opacity 0..100.
pub fn mix(source: usize, target: usize, shape: usize, opacity: usize) -> usize {
    let weight = shape * opacity;
    (source * (25500 - weight) + target * weight + 12750) / 25500
}
