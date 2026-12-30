// PhotoCraft ColorMatcher compares every straight RGBA channel independently.
pub fn close(a: i32, b: i32, tolerance: i32) -> bool {
    a - b <= tolerance && b - a <= tolerance
}
