// RGB8 Magic Wand, adapted from PhotoCraft's HalvedPairsVisible.
pub fn pair(a: i32, b: i32, x: i32, y: i32) -> i32 {
    // Round signed halves down by shifting both differences into positive range.
    let delta = (a - b + 256) / 2 - (x - y + 256) / 2;
    if delta < 0 { return 0 - 2 * delta; }
    2 * delta
}
