// PhotoCraft algo/erase.rs: opaque RGB8 Magic Eraser transition.
pub fn fringe(spread: f32, sum: f32, tol: f32) -> f32 {
    if spread <= tol { return 1.0; }
    let single = 106.0 + 0.25 * tol;
    let share = (sum - spread) / spread;
    let co = if share < 0.0 { 0.0 } else if share > 1.0 { 1.0 } else { share };
    1.0 - (spread - tol) / (single + (255.0 - single) * co)
}

// PhotoCraft selection::cmyk_ink_to_naive_rgb on inverted PSD bytes.
pub fn naive(paper: u32, inv_k: u32) -> u32 {
    (paper * inv_k * 2 + 255) / 510
}
