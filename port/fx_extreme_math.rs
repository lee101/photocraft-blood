// Packed RGB8 adaptation of PhotoCraft crates/algo/src/other.rs.
// Each 16-bit lane reserves bit 8 for the no-borrow flag.
pub fn higher(a: u32, b: u32) -> u32 {
    let flags = (0x01000100 + a - b) & 0x01000100;
    let mask = (flags >> 8) * 255;
    b ^ ((a ^ b) & mask)
}

pub fn wrapped(position: i64, distance: i64, length: i64) -> i64 {
    ((position - distance) % length + length) % length
}
