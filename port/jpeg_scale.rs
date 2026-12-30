// Integer-domain equivalents of PhotoCraft 364af956's jpeg_quality (save.rs)
// and quality_from_percent (jpeg_options_ui.rs), for 0..=12 and 1..=100.
pub fn quality_percent(level: usize) -> usize {
    1 + (level * 99 + 6) / 12
}
pub fn nearest_level(percent: usize) -> usize {
    ((percent - 1) * 12 + 49) / 99
}
