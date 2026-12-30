"""Cross-reader tests. Requires psd-tools 1.29 and Pillow; build openshopblood first."""
import json
import logging
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import Group, PixelLayer
from psd_tools.constants import Compression

logging.getLogger("psd_tools").setLevel(logging.ERROR)
binary = Path(__file__).resolve().parents[1] / "openshopblood"


def run(folder, commands):
    script = folder / "test.json"
    script.write_text(json.dumps({"commands": commands}))
    subprocess.run([binary, "--script", script], cwd=folder, check=True)


def rgba(image):
    # Transparent RGB isn't visible and is undefined in the composite.
    return image.convert("RGBA").convert("RGBa").tobytes()


def check(folder, psd):
    psd.save(folder / "source.psd")
    run(folder, [
        {"op": "open", "path": "source.psd"},
        {"op": "save", "path": "result.psd"},
        {"op": "save", "path": "result.png"},
    ])
    source = PSDImage.open(folder / "source.psd")
    result = PSDImage.open(folder / "result.psd")
    assert source.size == result.size
    assert [(x.name, x.kind) for x in source.descendants()] == [
        (x.name, x.kind) for x in result.descendants()
    ]
    expected = rgba(source.composite(force=True))
    assert rgba(result.composite(force=True)) == expected, "reopened layer pixels"
    assert rgba(result.topil()) == expected, "PSD merged preview"
    with Image.open(folder / "result.png") as flattened:
        assert flattened.size == source.size and rgba(flattened) == expected, "PNG export"


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    for method in Compression:
        doc = PSDImage.new("RGB", (19, 13))
        for i in range(12):
            image = Image.new("RGBA", (5, 5), (40 + i, 20 + i, 255 - i, 255))
            image.putpixel((2, 3), (100, 5, 90, 0))
            PixelLayer.frompil(image, doc, f"Layer {i}", top=i - 2, left=i * 2 - 3, compression=method)
        check(work, doc)
        print(method.name, "12 offset layers with masks OK")
    doc = PSDImage.new("RGB", (10, 10))
    nested = Group.new(Group.new(doc, "Folder"), "Inner folder")
    PixelLayer.frompil(Image.new("RGBA", (7, 8), (200, 0, 0, 255)), nested, "child")
    check(work, doc)
    print("nested groups OK")
    src = Image.new("RGBA", (321, 17), (1, 33, 165, 4))
    src.putpixel((320, 16), (7, 8, 9, 255))
    src.save(work / "input.png")
    run(work, [{"op": "open", "path": "input.png"}, {"op": "save", "path": "copy.png"}])
    with Image.open(work / "copy.png") as out:
        assert out.size == src.size and out.tobytes() == src.tobytes()
    print("low-alpha PNG OK")
