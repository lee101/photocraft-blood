// RGB8 specialization of PhotoCraft's apply_mask: multiply straight alpha by coverage.
pub fn bake(alpha: usize, coverage: usize) -> usize {
    (alpha * coverage + 127) / 255
}
