// PhotoCraft 364af956 smart_map/import.rs::code, expanded for rust2blood's
// unsigned integer subset. Inputs are the four ASCII bytes of a PSD key.
pub fn code(a: usize, b: usize, c: usize, d: usize) -> usize {
    ((a * 256 + b) * 256 + c) * 256 + d
}
