// craft-libs image-codecs/src/codecs/tiff_ifd.rs: describe and default_page.
pub fn kind(new_kind: u64, old_kind: u64) -> u64 {
    if new_kind & 4 != 0 { 2 } else if new_kind & 1 != 0 || old_kind == 2 { 1 } else { 0 }
}

pub fn primary(child: bool, kind: u64, width: u64, height: u64) -> bool {
    !child && kind == 0 && width > 0 && height > 0
}
