# openshopblood

Standalone pure-Blood (`v0.0.23`) reimplementation of [openshop](../openshop) — zero C engine code, using `extern service Sdl` strictly for SDL2/SDL2_ttf windowing, input, font rendering, and framebuffer readback in the desktop shell.

All math (`sin`, `cos`, `tan`, `acos`, `hypot`, `exp`, `exp2`, `ln`, `pow`, `sqrt`, `floor`, `ceil`, `trunc`, `abs`), compression (`std.compress.deflate`), checksums (`std.hash.crc32`), JSON (`std.json`), file I/O (`std.sys.Fs`), timing (`std.perf.now_ns`), and BMP/PNG/PPM/PGM/TGA/PSD codecs are written in pure Blood with zero `libm` dependency.

## Quick Start

```bash
export PATH="/nvme0n1-disk/toolchains/blood/bin:$PATH"

blood check
blood test
blood lint
blood build -o openshopblood

# Headless UI self-test (writes test-artifacts/editor-ui*.bmp)
SDL_VIDEODRIVER=dummy ./openshopblood --self-test-ui

# Exact 23-benchmark suite matching openshop/tools/bench.c
./openshopblood --bench 3

# Replay a JSON batch script headlessly
./openshopblood --script script.json

# Launch the interactive SDL2 desktop editor
./openshopblood
```

## Layout

- `package.blood` — manifest (`SDL2`, `SDL2_ttf` FFI link list only)
- `src/canvas.blood`, `src/blend.blood`, `src/gradient.blood`, `src/selection.blood` — core raster, 14 blend modes, gradients, selections
- `src/filters.blood`, `src/adjust.blood` — 18 filters + 8 basic & 13 advanced adjustments
- `src/brush_engine.blood`, `src/wet_paint.blood`, `src/pixel_tools.blood` — 17 brush presets w/ dab cache, wet media simulation, 7 retouch tools
- `src/layers.blood`, `src/history_state.blood`, `src/channels.blood` — 8-node layer stack (nested isolated + opt-in pass-through groups, clipping, masks, adjustments), undo/redo snapshots, 16 alpha channels
- `src/path.blood`, `src/text.blood` — vector paths w/ 8x8 AA rasterizer & strokes, OpenShop mono stroke font (CC0-1.0)
- `src/image_io.blood`, `src/psd.blood` — PNG/PPM/PGM/TGA/BMP codecs & flattened/layered PSD codec
- `src/document.blood` — document facade mirroring `openshop_api.h`, pattern fill, JSON batch runner
- `src/app_layout.blood`, `src/shortcuts.blood`, `src/sdl_ffi.blood`, `src/app.blood`, `src/main.blood` — SDL2 desktop shell, UI self-test, CLI
- `src/bench.blood` — 23-benchmark parity suite
- `src/*_tests.blood` — unit tests covering every module
- `docs/photoshop-parity.md` — honest parity report vs C `openshop` and Adobe Photoshop

## Safety & FFI Boundary

- Zero C engine sources.
- `extern service Sdl` and `std.Unsafe` are isolated strictly to `src/sdl_ffi.blood` (used only to read `SDL_Surface.{w,h}` returned by `TTF_RenderUTF8_Blended`).
- `std.Unsafe` is provided explicitly at the root in `src/main.blood` (Blood refuses helpers that silently provide `std.Unsafe`).
