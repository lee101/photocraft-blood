// Integer percentage specialization of PhotoCraft psd_export.rs::q255.
// The UI and batch callers validate the range 0..=100.
pub fn q255(percent: usize) -> usize {
    (percent * 255 + 50) / 100
}
