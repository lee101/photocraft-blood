use craft_jpeg::{ChromaSubsampling, Limits, Samples, decode, encode_baseline};
use std::{fs, process::Command};

const MAX_QUALITY: u8 = 12;
const WIDTH: usize = 173;
const HEIGHT: usize = 95;

fn read(encoded: &[u8]) -> Vec<u8> {
    let img = decode(encoded, &Limits::default(), None).unwrap();
    assert!(!img.damaged);
    assert_eq!(
        (img.width as usize, img.height as usize, img.components),
        (WIDTH, HEIGHT, 3)
    );
    let Samples::U8(samples) = img.samples else {
        panic!("not an RGB8 image")
    };
    samples
}

fn difference(first: &[u8], second: &[u8]) -> f64 {
    assert_eq!(first.len(), second.len());
    let sum: usize = first
        .iter()
        .zip(second)
        .map(|(&a, &b)| a.abs_diff(b) as usize)
        .sum();
    sum as f64 / first.len() as f64
}

fn main() {
    let editor = std::env::args_os().nth(1).unwrap();
    let mut rgb = Vec::new();
    for y in 0..HEIGHT {
        for x in 0..WIDTH {
            rgb.extend_from_slice(&[x as u8, (2 * y) as u8, ((x * 2 + y) / 2) as u8]);
        }
    }
    let header = format!("P6\n{WIDTH} {HEIGHT}\n255\n");
    fs::write("in.ppm", [header.as_bytes(), &rgb].concat()).unwrap();
    let mut ops = vec![r#"{"op":"open","path":"in.ppm"}"#.to_string()];
    for level in 0..=MAX_QUALITY {
        for fmt in ["baseline", "optimized", "progressive"] {
            ops.push(format!(r#"{{"op":"save","path":"{level}-{fmt}.jpg","quality":{level},"jpegFormat":"{fmt}"}}"#));
        }
    }
    for sub in [
        ChromaSubsampling::S444,
        ChromaSubsampling::S422,
        ChromaSubsampling::S420,
    ] {
        let jpg = encode_baseline(&rgb, WIDTH, HEIGHT, 3, 87, sub, &[]).unwrap();
        fs::write(format!("{sub:?}.jpg"), jpg).unwrap();
        ops.push(format!(
            r#"{{"op":"open","path":"{sub:?}.jpg"}},{{"op":"save","path":"{sub:?}.ppm"}}"#
        ));
    }
    fs::write(
        "script.json",
        format!(r#"{{"commands":[{}]}}"#, ops.join(",")),
    )
    .unwrap();
    assert!(
        Command::new(editor)
            .args(["--script", "script.json"])
            .status()
            .unwrap()
            .success()
    );
    for sub in ["S444", "S422", "S420"] {
        let expected = read(&fs::read(format!("{sub}.jpg")).unwrap());
        let actual = fs::read(format!("{sub}.ppm")).unwrap();
        let err = difference(&expected, actual.strip_prefix(header.as_bytes()).unwrap());
        println!("craft-jpeg {sub} import mean absolute channel error {err:.3}");
        assert!(err < 1.);
    }
    for level in 0..=MAX_QUALITY {
        let q = jpeg_quality(f64::from(level));
        assert_eq!(quality_from_percent(q.into()), level.into());
        let reference =
            encode_baseline(&rgb, WIDTH, HEIGHT, 3, q, ChromaSubsampling::S420, &[]).unwrap();
        let base = read(&fs::read(format!("{level}-baseline.jpg")).unwrap());
        for fmt in ["optimized", "progressive"] {
            let decoded = read(&fs::read(format!("{level}-{fmt}.jpg")).unwrap());
            assert!(base == decoded, "different pixels for {fmt} level {level}");
        }
        let err = difference(&base, &read(&reference));
        println!(
            "quality {level} ({q}%): all three formats identical decoded pixels, vs reference MAE {err:.3}"
        );
        assert!(err < 4.);
    }
}
