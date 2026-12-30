use photocraft_io::pattern_map::{read_pat, write_pat};
use std::{env, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args().nth(1).unwrap());
    let mut patterns = Vec::new();
    for i in 0..2 {
        let data = fs::read(folder.join(format!("{i}.pat"))).unwrap();
        let mut tiles = read_pat(&data).unwrap();
        assert_eq!(tiles.len(), 1);
        let tile = tiles.pop().unwrap();
        assert_eq!(tile.name, format!("Tūī 🌊 {i}"));
        assert_eq!((tile.width, tile.height), (137, 11));
        assert_eq!(tile.surface.format().channels(), 3 + i);
        let defined = photocraft_doc::Pattern::new(&tile.name, tile.surface.clone(), tile.width, tile.height);
        assert_eq!(tile.id, defined.id);
        patterns.push(tile);
    }
    let data = write_pat(&patterns).unwrap();
    fs::write(folder.join("library.pat"), data).unwrap();
}
