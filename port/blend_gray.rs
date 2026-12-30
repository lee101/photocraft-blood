// RGB8 specialization of PhotoCraft compose/src/composite.rs::blend_if_gray.
// For integer levels the half-level tie rounds down, not up.
pub fn gray(r: usize, g: usize, b: usize) -> usize {
    (30 * r + 59 * g + 11 * b + 49) / 100
}
