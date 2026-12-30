"""Compare displaced RGB Mixer Brush layers, including off-canvas pickup and deposits."""
from pathlib import Path
import tempfile

from check_fx import oracle
import check_press_extent


def fixture(folder):
    check_press_extent.fixture(folder, colors=3)


def compare(folder):
    check_press_extent.compare(folder, colors=3)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root, 'split', 'engine-paint')
        compare(root)
