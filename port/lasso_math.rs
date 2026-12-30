// Nonzero fill transitions in PhotoCraft's selection/lasso.rs.
pub fn starts(winding: i32, delta: i32) -> bool {
    winding == 0 && winding + delta != 0
}
pub fn ends(winding: i32, delta: i32) -> bool {
    winding != 0 && winding + delta == 0
}
