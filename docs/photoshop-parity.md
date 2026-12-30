# Photoshop Parity Status — `openshopblood`

This document tracks honest feature parity for `openshopblood` (pure Blood `v0.0.23`) compared to the reference C implementation (`/nvme0n1-disk/code/openshop`) and Adobe Photoshop.

## Parity vs C `openshop`

| Subsystem | Blood Module | Status | Notes |
| --- | --- | --- | --- |
| ARGB8888 Canvas | `src/canvas.blood` | Full parity | Exact checksum matches for primitives, flood fill, clone stamp, bilinear resize, extent resize, plus flip H/V, rotate 180, invert RGB, translate, corner warp |
| 14 Blend Modes | `src/blend.blood` | Full parity | Exact `7c2985c5` checksum across all 14 modes, channel/composite/cycle/name |
| Layer Stack & Hierarchy | `src/layers.blood` | Parity + extension | up to 1,024 nodes, nested isolated groups, expand/collapse, clipping masks, 8 adjustment-layer kinds, masks (enable/fill/pixel), visibility, lock, opacity, blend mode, solo, duplicate, delete, reorder, merge down/up, flatten, stamp visible, crop, resize image/canvas, checked composite. **Added:** opt-in `pass_through` group mode toggle! |
| History / Undo-Redo | `src/history_state.blood` | Full parity | Snapshots retain full node structure, masks, active layer, solo state |
| Adjustments (8 basic + 13 advanced) | `src/adjust.blood` | Full parity | B/C, HSL, Levels, Desaturate, Posterize, Threshold, Gaussian Blur, Sharpen + Curves (monotone cubic LUT), Exposure, Vibrance, B&W, Channel Mixer, Colour Balance, Selective Colour, Gradient Map, Photo Filter, Auto Contrast, Auto Levels, Shadows/Highlights, per-channel Invert |
| 18 Filters | `src/filters.blood` | Full parity (sequential) | All 18 filters with exact defaults and exact benchmark checksums; multi-threaded `std.tasks.PoolTasks` acceleration is not yet wired in (see note below) |
| 17 Brush Presets & Dab Cache | `src/brush_engine.blood` | Full parity | All 17 deterministic seeded presets including natural media and wet dispatch; 4-entry quadrant dab cache (radius <= 128); exact checksum matches for all 6 stamp/stroke benchmarks |
| Wet Media Simulation | `src/wet_paint.blood` | Full parity | Seeded paper, moisture + 3 pigment fields, diffusion, capillary edges, granulation, rewetting, drying, selection-clamped composite; exact `ce4a05fe` checksum |
| Selections | `src/selection.blood` | Full parity | Replace/add/subtract, rect, ellipse, magic wand, freehand & polygon lasso, feather, grow/shrink/smooth morphology, stash/restore, `clamp_edit`, bounds |
| Gradients | `src/gradient.blood` | Full parity | Linear & radial gradients, `gradient_lerp_argb` |
| 7 Retouch Tools | `src/pixel_tools.blood` | Full parity | Smudge, Dodge, Burn, Sponge (sat/desat), Blur, Sharpen, Heal with dirty rect, alpha preservation, selection masking |
| Vector Paths | `src/path.blood` | Full parity | Move/line/cubic/quadratic/close, bounds, affine transforms, adaptive flattening, 8x8 AA even-odd/nonzero fills, strokes with caps/joins/miter/dashes, `path_to_selection`, `path_from_marquee` |
| Embedded Smart Objects | `src/smart*.blood` | Partial extension | Place, edit contents, replace, copy and projective transform; [interoperability tests and limits](photocraft-parity.md#embedded-smart-objects) |
| Editable Type | `src/type_*.blood` | Partial extension | Point and box text, selections and clipboard, native outline rendering and [PSD/TIFF coverage](photocraft-parity.md#editable-type) |
| Stroke Text Engine | `src/text.blood` | Full parity | Original OpenShop mono stroke font (CC0-1.0), layout/wrap/align/weight/italic/rotation, measure, `text_to_path`, masked raster rendering |
| Alpha Channels | `src/channels.blood` | Full parity | 16 named alpha channels, add/remove/rename/reorder, save/load selection, 5 channel ops w/ invert, ARGB split/merge, overlay export/import, thumbnails |
| Raster Image Codecs | `src/image_io.blood` | Full parity + headless BMP | PNG (8-bit types 0/2/3/4/6, all 5 filters, stored/fixed/dynamic inflate via `std.compress.deflate`, tRNS, CRC32 via `std.hash.crc32`), PPM/PGM, TGA 24/32 raw/RLE, **plus pure-Blood 24/32-bit uncompressed BMP encode/decode** (no SDL needed for BMP!) |
| JPEG Codec | `src/jpeg.blood` | Partial | 8/12-bit Huffman input to RGB8, EXIF orientation, three 4:2:0 export formats; [evidence and limitations](photocraft-parity.md#jpeg-options-and-interoperability) |
| TIFF Codec | `src/tiff.blood` | Partial | Classic TIFF and BigTIFF RGB8, CMYK8, Lab8 and Gray8, Bitmap import, layered tag 37724, per-page orientation, page selection, pyramid, raw/ZIP/LZW/PackBits preview export; [limits and external tests](photocraft-parity.md#rgb8-tiff-interoperability) |
| PSD Codec | `src/psd.blood` | Full parity | Flattened raw+RLE save/load, ZIP and ZIP-prediction import + layered RGB8 save/load with `lsct` nested groups, `osAj` adjustment records, `osIx` ordering, PackBits RLE, masks, clipping, Pascal/Unicode `luni` names (incl. surrogate pairs), transactional load; see [cross-reader tests](photocraft-parity.md) |
| Document Facade & Batch CLI | `src/document.blood` | Parity + extensions | Mirrors `openshop_api.h` surface + extension dispatch (`.psd`/`.png`/`.ppm`/`.pgm`/`.tga`/`.bmp`). **Added:** tiled `pattern_fill` and `--script FILE` JSON batch command runner (inspired by `openshop-api.mjs`) |
| Layout, Shortcuts & SDL2 Shell | `src/app_layout.blood`, `src/shortcuts.blood`, `src/sdl_ffi.blood`, `src/app.blood` | Core parity | `1280x800` default / `640x480` min, 25-tool rail, options bar, status bar, color swatches + expandable Hue/SV picker, brush shape/size/opacity/hardness sliders, layer opacity slider, scrollable layer panel with thumbnails/visibility/lock/group/clip/adj indicators, File/Layer/Select menus, document tabs, inline filename open/save, undo/redo, zoom/pan/fit, compact mode (`Tab`), `--self-test-ui` headless QA saving `test-artifacts/editor-ui*.bmp` |
| 23-Benchmark Suite | `src/bench.blood` | Exact 23/23 match | Built in via `./openshopblood --bench [N]`; matches all 23 FNV-1a checksums of `openshop/tools/bench.c` |

## Extensions Beyond C `openshop`

1. **Pass-through group blending** (`LayerNode.pass_through`, `LayerStack.set_pass_through`, `Document.set_group_pass_through`) — children composite directly onto the parent buffer instead of isolating into a transparent group surface when opacity is 100%, Normal blend, and unmasked.
2. **Tiled pattern fill** (`Document.pattern_fill`) — repeatable pattern fill with offset, opacity, and selection masking.
3. **Pure-Blood BMP codec** (`encode_bmp` / `decode_bmp`) — removes SDL dependency from headless BMP read/write and UI self-test screenshot export.
4. **Optional zlib-compressed PNG export** (`encode_png(..., compress: true)`) via Blood's `std.compress.deflate.deflate_zlib` (stored deflate remains default for fast deterministic export).
5. **CLI JSON batch runner** (`./openshopblood --script FILE`) — replays declarative JSON drawing/layer/filter/selection/save command lists headlessly using `std.json`.

## Honest Remaining Gaps vs Adobe Photoshop

- **Layer count & PSD interoperability:** Limited to 1,024 nodes and 1,023-byte UTF-8 layer names; PSD exports OpenShop's private `8BIM/osAj` and `8BIM/osIx` blocks rather than native Photoshop adjustment records, externally linked smart objects, preserved off-canvas pixels, CMYK/Lab modes, or arbitrary styled text. Pass-through group state now persists via the PSD `lsct` `"pass"` key.
- **UI depth:** No mixed-style type editing, movable existing path anchors, brush preset picker popup UI (preset name displays in options bar), advanced Refine Edge UI, interactive channel/quick-mask panel, panel docking, tablet pressure, native OS file dialogs, or Edit/Image/View menus. Raster thumbnails sample a miniature over a checkerboard.
- **Color management & codecs:** 8-bit RGB only (no ICC profiles, 16/32-bit HDR, native CMYK, Lab, BigTIFF, WebP, or interlaced/Adam7 PNG).
- **Non-destructive effects & smart objects:** No layer styles (drop shadow, stroke, bevel), [limited Smart Filters](photocraft-parity.md#smart-filters), no vector shape layers, no content-aware fill/heal (heal uses statistical ring + offset blend).
- **Parallel filter execution:** `filters.blood` is currently sequential (matching exact single-threaded determinism). Wiring `std.tasks.PoolTasks` for `box_blur` / `gaussian_blur` on large canvases (`>= 262,144` pixels) is straightforward future work that would close the gap vs C's 16-thread `pthread` pool on those 4 benchmarks.
- **Atomic file replacement:** `std.sys.Fs.write` writes directly rather than temp-file + `rename` like C `image_io.c` / `psd.c`.
- **Single-key shortcut conflicts:** Preserves C OpenShop's dual bindings without a configurable shortcut editor.
