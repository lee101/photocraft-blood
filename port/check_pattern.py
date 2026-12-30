"""Round-trip sharp-selection captures through PhotoCraft's RGB8 PAT library."""
from pathlib import Path
import tempfile

from PIL import Image
from check_fill import run
from check_fx import oracle


def fixture(folder):
    for i in range(2):
        image = Image.new("RGBA", (256, 256))
        for y in range(11):
            for x in range(137):
                image.putpixel((3+x, 7+y), (x, 12*y, 170, 255 if not i else (x*13+y) % 256))
        image.save(folder / f"{i}.png")
        run(folder, [dict(op="load", path=f"{i}.png"),
                     dict(op="select_rect", x0=3, y0=7, x1=139, y1=17),
                     dict(op="export_pat", name=f"Tūī 🌊 {i}", path=f"{i}.pat")], 0)


def compare(folder):
    for i in range(2):
        tile = Image.open(folder / f"{i}.png").crop((3, 7, 140, 18))
        expected = Image.new("RGBA", (256, 256))
        for y in range(0, 256, tile.height):
            for x in range(0, 256, tile.width):
                expected.paste(tile, (x, y))
        for path, index in [(f"{i}.pat", 0), ("library.pat", i)]:
            run(folder, [dict(op="tile_pat", path=path, value=index),
                         dict(op="save", path="out.png")], 0)
            actual = Image.open(folder / "out.png").convert("RGBA")
            assert actual.convert("RGBa").tobytes() == expected.convert("RGBa").tobytes(), path
    print("PAT: opaque and transparent RGB8, raw and PhotoCraft RLE: 4 tiled grids match")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder, "pattern", "engine-core")
        compare(folder)
