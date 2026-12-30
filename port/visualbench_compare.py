#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.0", "numpy>=1.26", "scikit-image>=0.22"]
# ///
"""Visual-parity benchmark harness for openshopblood (PhotoCraft pure-Blood port).

Compares visualbench/ref/*.png against visualbench/blood/*.png:
  - Normalizes dimensions (scales/center-crops blood to ref size when needed)
  - Computes SSIM, MAE (mean absolute error, 0..255), and composite score
  - Writes 3-up side-by-side diffs (REF | BLOOD | ABS DIFF x3) to visualbench/diff/*.png
  - Writes visualbench/verdict.json with per-screen metrics and aggregate gate status

Usage:
    uv run port/visualbench_compare.py
    uv run port/visualbench_compare.py --convert-bmps test-artifacts --init-ref
    uv run port/visualbench_compare.py --screens editor-ui,editor-ui-compact --max-mae 12 --min-ssim 0.90
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_REF_DIR = os.path.join(ROOT, "visualbench", "ref")
DEFAULT_BLOOD_DIR = os.path.join(ROOT, "visualbench", "blood")
DEFAULT_DIFF_DIR = os.path.join(ROOT, "visualbench", "diff")
DEFAULT_VERDICT = os.path.join(ROOT, "visualbench", "verdict.json")

LABEL_H = 34

# Core deterministic UI screens captured by `--self-test-ui` into test-artifacts/*.bmp.
DEFAULT_BMP_PATTERNS = [
    "editor-ui*.bmp",
    "blending.bmp",
    "brightness.bmp",
    "channels.bmp",
    "bevel.bmp",
    "drop-shadow.bmp",
    "canvas-size.bmp",
]


@dataclass
class ScreenResult:
    screen: str
    ref_path: str | None
    blood_path: str | None
    diff_path: str | None
    ref_size: list[int] | None
    blood_size: list[int] | None
    mae: float | None
    ssim: float | None
    score: float | None
    passed: bool
    note: str


def composite_score(ssim: float, mae: float) -> float:
    return ssim * 100.0 - (mae / 255.0) * 20.0


def load_rgb(path: str) -> tuple[np.ndarray, tuple[int, int]] | None:
    try:
        with Image.open(path) as im:
            rgb = im.convert("RGB")
            return np.asarray(rgb, dtype=np.float32), rgb.size
    except Exception as exc:
        print(f"  ! cannot read {path}: {exc}", file=sys.stderr)
        return None


def fit_to_target(arr: np.ndarray, target_size: tuple[int, int]) -> np.ndarray:
    """Resize/center-crop arr to match target_size (width, height)."""
    w, h = target_size
    im = Image.fromarray(arr.astype(np.uint8))
    if im.size != (w, h):
        scale = max(w / im.width, h / im.height)
        nw, nh = max(w, round(im.width * scale)), max(h, round(im.height * scale))
        im = im.resize((nw, nh), Image.LANCZOS)
        left, top = (nw - w) // 2, (nh - h) // 2
        im = im.crop((left, top, left + w, top + h))
    return np.asarray(im, dtype=np.float32)


def compute_mae(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.abs(a - b).mean())


def compute_ssim(a: np.ndarray, b: np.ndarray) -> float:
    from skimage.metrics import structural_similarity

    return float(structural_similarity(a, b, channel_axis=2, data_range=255.0))


def load_font() -> ImageFont.ImageFont:
    for path in (
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ):
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, 15)
            except Exception:
                pass
    return ImageFont.load_default()


def write_diff_composite(
    ref: np.ndarray,
    blood: np.ndarray,
    diff: np.ndarray,
    out_path: str,
    title: str,
    stats: str,
) -> None:
    w, h = ref.shape[1], ref.shape[0]
    gap, pad = 10, 16
    canvas_w = pad * 2 + w * 3 + gap * 2
    canvas_h = pad * 2 + h + LABEL_H + 26
    canvas = Image.new("RGB", (canvas_w, canvas_h), (24, 24, 28))
    draw = ImageDraw.Draw(canvas)
    f = load_font()
    draw.text((pad, pad), f"{title}   {stats}", fill=(235, 235, 240), font=f)
    y = pad + 22
    panels = (
        (ref, "REF  baseline"),
        (blood, "BLOOD  openshopblood"),
        (np.clip(diff * 3.0, 0, 255), "ABS DIFF  x3"),
    )
    for i, (arr, caption) in enumerate(panels):
        x = pad + i * (w + gap)
        canvas.paste(Image.fromarray(arr.astype(np.uint8)), (x, y))
        draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(70, 70, 78))
        draw.text((x + 2, y + h + 4), caption, fill=(170, 170, 180), font=f)
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    canvas.save(out_path, optimize=True)


def convert_bmps(bmp_dir: str, blood_dir: str, ref_dir: str | None, init_ref: bool) -> list[str]:
    os.makedirs(blood_dir, exist_ok=True)
    if init_ref and ref_dir:
        os.makedirs(ref_dir, exist_ok=True)
    matched: list[str] = []
    seen: set[str] = set()
    for pattern in DEFAULT_BMP_PATTERNS:
        for path in sorted(glob.glob(os.path.join(bmp_dir, pattern))):
            if path not in seen:
                seen.add(path)
                matched.append(path)
    converted: list[str] = []
    for bmp_path in matched:
        stem = os.path.splitext(os.path.basename(bmp_path))[0]
        blood_png = os.path.join(blood_dir, f"{stem}.png")
        with Image.open(bmp_path) as im:
            rgb = im.convert("RGB")
            rgb.save(blood_png, optimize=True)
            if init_ref and ref_dir:
                ref_png = os.path.join(ref_dir, f"{stem}.png")
                if not os.path.exists(ref_png):
                    rgb.save(ref_png, optimize=True)
        converted.append(stem)
    return converted


def discover_screens(ref_dir: str, blood_dir: str, only: list[str] | None) -> list[str]:
    stems: set[str] = set()
    for directory in (ref_dir, blood_dir):
        if os.path.isdir(directory):
            for entry in os.listdir(directory):
                if entry.lower().endswith(".png"):
                    stems.add(os.path.splitext(entry)[0])
    ordered = sorted(stems)
    if only:
        ordered = list(dict.fromkeys(only))
    return ordered


def main() -> int:
    ap = argparse.ArgumentParser(description="openshopblood visualbench comparator")
    ap.add_argument("--ref-dir", default=DEFAULT_REF_DIR)
    ap.add_argument("--blood-dir", default=DEFAULT_BLOOD_DIR)
    ap.add_argument("--diff-dir", default=DEFAULT_DIFF_DIR)
    ap.add_argument("--verdict", default=DEFAULT_VERDICT)
    ap.add_argument("--convert-bmps", help="Convert deterministic UI BMPs from this directory into --blood-dir")
    ap.add_argument("--init-ref", action="store_true", help="Seed missing --ref-dir PNGs from converted BMPs")
    ap.add_argument("--screens", help="Comma-separated subset of screen stems")
    ap.add_argument("--max-mae", type=float, default=12.0, help="Gate: max MAE (0..255)")
    ap.add_argument("--min-ssim", type=float, default=0.90, help="Gate: min SSIM (0..1)")
    ap.add_argument("--worst", type=int, default=0, help="Print N worst screens")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    if args.convert_bmps:
        converted = convert_bmps(args.convert_bmps, args.blood_dir, args.ref_dir, args.init_ref)
        if not args.quiet:
            print(f"converted {len(converted)} BMP screen(s) from {args.convert_bmps} -> {args.blood_dir}")

    only = [s.strip() for s in args.screens.split(",") if s.strip()] if args.screens else None
    screens = discover_screens(args.ref_dir, args.blood_dir, only)
    if not screens:
        print("no PNG screens found in ref or blood directories", file=sys.stderr)
        return 1

    results: list[ScreenResult] = []
    for screen in screens:
        ref_path = os.path.join(args.ref_dir, f"{screen}.png")
        blood_path = os.path.join(args.blood_dir, f"{screen}.png")
        has_ref = os.path.exists(ref_path)
        has_blood = os.path.exists(blood_path)
        if not has_ref:
            results.append(
                ScreenResult(screen, None, blood_path if has_blood else None, None, None, None, None, None, None, False, "ref missing")
            )
            continue
        if not has_blood:
            results.append(
                ScreenResult(screen, ref_path, None, None, None, None, None, None, None, False, "blood missing")
            )
            continue

        loaded_ref = load_rgb(ref_path)
        loaded_blood = load_rgb(blood_path)
        if loaded_ref is None or loaded_blood is None:
            results.append(
                ScreenResult(screen, ref_path, blood_path, None, None, None, None, None, None, False, "unreadable image")
            )
            continue

        ref_arr, ref_size = loaded_ref
        blood_arr, blood_size = loaded_blood
        note = ""
        if blood_size != ref_size:
            blood_arr = fit_to_target(blood_arr, ref_size)
            note = f"resized {blood_size[0]}x{blood_size[1]}->{ref_size[0]}x{ref_size[1]}"

        mae = compute_mae(ref_arr, blood_arr)
        try:
            ssim = compute_ssim(ref_arr, blood_arr)
        except Exception as exc:
            raise SystemExit(f"ssim failed for {screen}: {exc!r}")

        score = composite_score(ssim, mae)
        passed = mae <= args.max_mae and ssim >= args.min_ssim
        diff_path = os.path.join(args.diff_dir, f"{screen}.png")
        stats = f"MAE={mae:6.2f}   SSIM={ssim:.4f}   score={score:.2f}"
        write_diff_composite(
            ref_arr,
            blood_arr,
            np.abs(ref_arr - blood_arr),
            diff_path,
            f"{screen} ({ref_size[0]}x{ref_size[1]})",
            stats,
        )
        results.append(
            ScreenResult(
                screen=screen,
                ref_path=os.path.relpath(ref_path, ROOT),
                blood_path=os.path.relpath(blood_path, ROOT),
                diff_path=os.path.relpath(diff_path, ROOT),
                ref_size=[ref_size[0], ref_size[1]],
                blood_size=[blood_size[0], blood_size[1]],
                mae=round(mae, 4),
                ssim=round(ssim, 6),
                score=round(score, 4),
                passed=passed,
                note=note,
            )
        )

    scored = [r for r in results if r.ssim is not None and r.mae is not None and r.score is not None]
    passed_list = [r for r in scored if r.passed]
    failed_list = [r for r in scored if not r.passed]
    missing_list = [r for r in results if r.ssim is None]

    mean_ssim = sum(r.ssim for r in scored) / len(scored) if scored else 0.0
    mean_mae = sum(r.mae for r in scored) / len(scored) if scored else 0.0
    mean_score = sum(r.score for r in scored) / len(scored) if scored else 0.0
    gate_pass = len(scored) > 0 and len(failed_list) == 0 and len(missing_list) == 0

    hdr = f"{'screen':<30}{'MAE':>9}{'SSIM':>9}{'score':>9}  {'status':<6}  note"
    if not args.quiet:
        print(hdr)
        print("-" * len(hdr))
        for r in results:
            mae_s = f"{r.mae:9.2f}" if r.mae is not None else f"{'-':>9}"
            ssim_s = f"{r.ssim:9.4f}" if r.ssim is not None else f"{'-':>9}"
            sc_s = f"{r.score:9.2f}" if r.score is not None else f"{'-':>9}"
            st = "PASS" if r.passed else ("MISS" if r.ssim is None else "FAIL")
            print(f"{r.screen:<30}{mae_s}{ssim_s}{sc_s}  {st:<6}  {r.note}")
        print("-" * len(hdr))
        print(
            f"scored {len(scored)}/{len(results)}  passed={len(passed_list)}  failed={len(failed_list)}  "
            f"mean_ssim={mean_ssim:.4f}  mean_mae={mean_mae:.2f}  mean_score={mean_score:.2f}"
        )

    if args.worst and scored:
        worst = sorted(scored, key=lambda r: r.score or 0.0)[: args.worst]
        print(f"\nworst {len(worst)}:")
        for r in worst:
            print(f"  {r.screen:<30} score={r.score:7.2f} MAE={r.mae:6.2f} SSIM={r.ssim:.4f} -> {r.diff_path}")

    verdict_payload = {
        "status": "PASS" if gate_pass else "FAIL",
        "thresholds": {
            "max_mae": args.max_mae,
            "min_ssim": args.min_ssim,
        },
        "summary": {
            "total": len(results),
            "scored": len(scored),
            "passed": len(passed_list),
            "failed": len(failed_list),
            "missing": len(missing_list),
            "mean_ssim": round(mean_ssim, 6),
            "mean_mae": round(mean_mae, 4),
            "mean_score": round(mean_score, 4),
        },
        "screens": [
            {
                "screen": r.screen,
                "ref_path": r.ref_path,
                "blood_path": r.blood_path,
                "diff_path": r.diff_path,
                "ref_size": r.ref_size,
                "blood_size": r.blood_size,
                "mae": r.mae,
                "ssim": r.ssim,
                "score": r.score,
                "passed": r.passed,
                "note": r.note,
            }
            for r in results
        ],
    }
    verdict_dir = os.path.dirname(args.verdict)
    if verdict_dir:
        os.makedirs(verdict_dir, exist_ok=True)
    with open(args.verdict, "w") as fh:
        json.dump(verdict_payload, fh, indent=2)
        fh.write("\n")

    return 0 if gate_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
