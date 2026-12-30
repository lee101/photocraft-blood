# PhotoCraft parity, revision 364af956a07dc1e55bced37308359ab933243d22

The reference is the pinned Rust application, not the C OpenShop benchmark. The 171 entries in its eight scorecards are a starting checklist, not an exhaustive definition of parity. Upstream "done" flags are not results for this editor.

## Tested subset

- **Bevel & Emboss (partial):** `port/check_bevel.py` checks 284 RGB8 layer-style cases: Inner and Outer Bevel, Emboss and Pillow Emboss, each with Smooth, Chisel Hard and Chisel Soft. It checks rendered pixels, PSD exchange in both directions, descriptor settings and edited layered TIFF reopen within one premultiplied RGBA level. Cases include an antialiased diagonal tip and ellipse, alpha, zero Fill, direction, local and global light, separate highlight and shadow blends, gloss and height profiles and combinations with strokes, glows and shadows. The desktop test edits technique, style, depth, profile and shadow opacity, then applies, undoes and redoes. Like the pinned CPU renderer, the two anti-alias flags round-trip but do not change bevel shading. Only one bevel per layer is supported. Arbitrary antialiased paths, groups, all blend modes and HDR are not verified.
  The renderer crops height, distance and lighting planes to the caster plus kernel support, retaining the full local effects region for raised profiles and exterior textures. On this Mac, `port/bench_bevel.py` (2048x1536, Chisel Soft Pillow, PNG export, five timed runs per build) went from 482 to 276 ms median versus the uncropped implementation with identical PNGs. This is not a speed comparison to PhotoCraft.
- **Stroke Emboss:** `port/check_stroke_emboss.py` adds 102 raster cases with absent, disabled, transparent, centered, inside, outside and mixed strokes; solid, gradient and pattern fills; both distance metrics; and the three techniques. Inside strokes shade with the layer, centered and mixed bands shade after compositing, and outside-only strokes apply coverage after lighting. Zero paint opacity does not disable the geometric band.
- **Bevel texture:** `port/check_bevel_texture.py` adds 34 cases with procedural and imported PAT tiles, partial alpha, link and reference-point movement, scale, inversion, signed depth, stroke and pattern overlay combinations. The desktop test changes and restores texture depth and inversion. Both additional suites compare live pixels, PSD exchange, effects descriptors and edited layered TIFFs with the same one-level tolerance. Vector stroke outlines, arbitrary masks, multiple bevel instances and texture placement on groups remain outside this evidence.
- **Inner Glow and Outer Glow:** `port/check_glow.py` checks 192 RGB8 raster cases against the pinned renderer, including both glows together, Precise and Softer, edge and center, fractional size, spread/choke, range, contours, Gaussian anti-aliasing, gradients, noise, jitter and mixed effect stacks. It compares live output, PSD exchange in both directions, glow descriptors and edited layered TIFF reopen. Pixel tolerance: one premultiplied RGBA level. SDL tests exercise gradient editing, source and technique, apply, undo and redo. Duplicate glows of one kind prevent a lossy layered save. Group and clipping behavior and arbitrary combinations of gradient interpolation, contour and noise remain unverified.
- **Shadow contours:** `port/check_contour.py` compares 120 cases to pinned PhotoCraft, including all 12 standard presets on both shadows, smooth and corner points, unsorted and duplicate inputs, 64-point curves, overlapping shadows and Gaussian anti-aliasing (including its exclusions). The native renderer solves each smooth run once and samples a 4096-entry table. Live RGBA and PSD/TIFF reopen are separate checks: the PSD writer retains at most 16 points by greatest vertical deviation. The test compares the actual retained coordinates, flags and names and uses the pinned reopened rendering for reduced curves, not the unreduced live pixels. Tolerance: one premultiplied RGBA level.
- **Satin:** `port/check_satin.py` checks 72 RGB8 raster cases, the same pixel tolerance and file exchange, including all presets, size 0/1, fractional size, angle and distance, inversion, anti-aliasing, alpha and zero Fill, replacement and mixed effects. Both offsets sample one cropped blur plane. Only one Satin is representable by PSD ChFX; like extra Pattern Overlays, extra instances prevent a layered save rather than silently disappearing. SDL checks preview, parameter and preset changes, apply, undo and redo.
- **SHC:** `port/check_contour_lib.py` exchanges contour libraries with pinned engine-core, checking v1 input, Unicode and duplicate names, corner flags, order and byte-identical v2 output in both directions. Native tests reject truncated input. SDL checks adding and dragging a point, setting a corner, saving and reloading it. Session-scoped library only; no persistent preset manager, inline base64 exchange or list command. Bounds: 1000 user contours, 64 editable points each.
- **Drop Shadow, Inner Shadow and Global Light:** `port/check_shadow.py` checks 87 RGB8 raster cases against pinned PhotoCraft within one premultiplied RGBA level. Tests compare PSDs both ways, shadow descriptors and light resources (1037, 1049), visibility edits and layered ZIP TIFF reopen. They cover default Multiply, Normal, fractional blur, Size 0/1, spread/choke, distant offsets, noise, knockout, partial alpha, zero Fill, stacked and mixed effects, global angle wrapping and replacement. SDL tests change both shadows and shared lighting and exercise undo and redo. Application-wide lighting preferences and group/knockout-mode interactions are not verified.
  The CPU renderer crops maps to source coverage plus kernel support and reuses the same blur for matching shadows with different offsets. On this Mac `port/bench_shadow.py` (2048x1536, two drop shadows, one inner shadow, PNG output) took 357.4 ms vs 505.8 ms before cropping and sharing, median of five alternating runs after warm-up, identical PNG bytes. This compares OpenShop builds, not PhotoCraft.
- **Layer Style Stroke:** `port/check_edge.py` compares 90 RGB8 raster cases to pinned PhotoCraft within one premultiplied RGBA level, including PSD exchange in both directions, visibility edits, layered TIFF reopen and undoing the visibility change. Cases include inside/center/outside, fractional widths, 19 vs 20 px exterior distance fields, canvas edges, partial alpha, zero Fill, Normal and Multiply, multiple strokes, solid/gradient/Shape Burst/pattern paint and hidden RGB under transparent pixels. The SDL test changes width, alignment and Shape Burst, then undoes and redoes. This is separate from vector outlines and Stroke Path. Mask interactions, other blends, non-raster layers and combined advanced effects are not verified. The overprint flag round-trips as metadata.
  The renderer shares distance maps per layer, with chamfer sweeps for narrow strokes and a linear-time Euclidean transform for outside widths of at least 20 px. Transparent pixels beyond all active exterior bands skip blending.
- **Color Overlay:** `port/check_overlay.py` tests 33 raster stacks against pinned engine-core and compose, using transparent and opaque backdrops, partial alpha, zero Fill, default red, two overlays, replacement, removal, master and item visibility, Normal, Multiply, Screen, Overlay and Soft Light. Compares 256x256 premultiplied RGBA within one level per channel, including both writers' PSDs, edits, layered ZIP TIFF reopen and toggling back. The SDL test exercises live preview, cancel, apply, undo and redo. Flat stacks use the tile compositor without allocating group scratch planes.
- **Gradient Overlay:** the same oracle adds 60 cases (93 total). These cover default Gray to White, five layouts, scaled endpoints and offsets, reverse, dither, Classic/Smooth/Perceptual/Linear, color and opacity stops, Multiply, multiple gradients and mixed color/gradient stacks. The odd-size case has a translucent border outside the half-opaque bounds. The SDL test selects Radial and adds a stop with undo/redo. Horizontal and vertical samples are reused only for undithered linear gradients when projected positions agree across each entire row or column.
- **Pattern Overlay:** `port/check_pattern_overlay.py` compares 57 more 256x256 raster cases against the pinned renderer and both PSD writers. Includes seven presets, a transparent 8x5 PAT tile, linked/unlinked placements, scale 1–1000%, signed quarter turns, fractional and negative phase, rotated minification, mixed overlay kinds, zero Fill, reference points and translation. It compares tile IDs and explicit PSD reference points, edits visibility, reopens layered ZIP TIFF and toggles back. SDL tests cover picker, placement, cancel, undo/redo and removal of unused preview tiles. Native tests cover copied trees, reference transforms, atomic resolution and refusal to discard extra pattern instances.
  The single PSD `patternFill` key cannot encode a second Pattern Overlay. The pinned writer keeps the first; OpenShop rejects a lossy layered save. Other modes, groups, clipping, knockout, advanced blending combinations, all stop interpolation combinations and non-raster frames remain unverified. Replacement handles the three overlay kinds, strokes, supported bevels, Satin, both glows, both shadows and global light, not bundled blending options.

- **Batch PAT tiles:** `port/check_pattern.py` sends two selected 137x11 composites through PhotoCraft's PAT reader and writer, then compares four 256x256 premultiplied grids exactly (opaque/alpha, native raw and PhotoCraft PackBits). Supports RGB8 full planes, optional sheet transparency, up to 67,108,864 pixels total. No partial planes, higher depths, other colour modes or synchronized global preset library yet.

- **Pattern Fill:** 25 of these cases cover the seven procedural presets, opaque and transparent content, signed quarter turns with odd/even tile dimensions, scales 1–1000%, rotated sampling, linked masks and fractional phase. The PAT harness also compares captured tile IDs to PhotoCraft's constructor. The dummy SDL workflow cancels a capture, switches presets, adjusts placement, drags, commits, undoes, redoes and snaps to origin. Catalog and fill data are document-local. This suite tests standalone RGB8 pattern fills. See shape tests below for vector textures. No style overlay or general preset management claim.
- **Pattern performance:** At an exact repeating scale the sampler renders one period and copies the rest of the rows/columns. On this Mac a 2048x1536 Paper Noise fill at 200%, then 50% with fractional phase, and PNG save took 971.0 vs 2590.6 ms before reuse, median of five alternating runs after warm-up, identical PNG. Reproduce with `PATTERN=1 python3 port/bench_shape.py ./openshopblood`. Arbitrary rotations do not use that shortcut.
- **Standalone fill layers:** Layer > Fill Layer... supports solid RGBA, editable gradients, masks from selections and dragging the endpoints. The SDL dummy test creates a gradient from a selection, drags across the canvas, changes interpolation and smoothness, checks preview against the committed image, cancels a change and checks undo/redo. Native tests cover Fill Behind under a clip group, mask movement, resizing, locking, duplication and explicit rasterization.
- `port/check_paint.py` checks 101 cases (505 reference grids) against pinned PhotoCraft engine-core at 256x256, within one premultiplied RGBA level. Covers five gradient styles, five interpolation methods, smoothness, selection masks, angle, offset, opacity and stop changes, solid fills and empty-layer conversion. Both editors open both PSDs and edit each imported fill. OpenShop then saves, reopens and rasterizes layered ZIP TIFF. The oracle also compares PhotoCraft rendering both PSDs directly before and after editing, and checks the live edits before TIFF export. Eight inputs have externally changed opacity midpoints and untouched cached pixels. As in PhotoCraft, OpenShop displays the authored pixels until the first edit or mask reframe.
- Opening the same 2048x1536 Smooth diamond gradient PSD four times and saving a PNG took 391.3 vs 563.3 ms when regenerating each fill on import (Mac, median of five alternating runs after warm-up, identical PNG). Reproduce with `FILL_IMPORT=1 python3 port/bench_shape.py ./openshopblood`.
- On this Mac, 12 alternating horizontal/vertical Smooth gradient edits at 2048x1536 plus PNG export took 289.7 vs 399.4 ms before splitting full-canvas output from coverage-masked sampling (median of five alternating runs after warm-up, identical PNG). This measures that workload only. Use `PAINT=1 python3 port/bench_shape.py ./openshopblood`.

- **RGB8 blend functions:** all 33 layer modes plus a separate group Pass Through flag. With the pinned source in ../photocraft, run `python3 port/check_blends.py` from this directory's parent. The harness compiles the Rust reference functions directly, without Cargo, and compares 65,536 deterministic RGB pairs per mode. It exhausts red-channel pairs; green and blue are correlated. Opaque inputs except for Dissolve, which uses varying alpha across a 257-pixel row. Acceptance: at most one byte level per channel. This is not bit-exact or an alpha-stack, colour-management or HDR test.
- **Layer integration:** `make test test-ui` checks the fast tiled compositor against the general compositor, undo from the panel, masked half-opacity Pass Through over an opaque parent, and internal PSD round trips. The six Paint.NET-specific modes use a private osBm record with a Normal fallback; other editors may show a different layered result. Standard modes use PSD keys. Group Pass Through uses lsct. Clipped pass-through groups still use the isolated path.
- **LUTs:** 8-bit chart export only, not full floating-point layer-stack baking. See port/README.md.
- **Regression:** the 14-mode benchmark intentionally retains the original C workload. Its checksum does not validate the 19 additional modes.

## Shape layers (partial, RGB8)

- `port/check_shape.py`: 178 cases against pinned engine-core, within one premultiplied RGBA level at 256x256. Includes asymmetric rounded rectangles, ellipses, lines, rounded triangles, polygons, stars, compound paths, path conversion and five selection traces (including 4 and 12 px feather). PSD exchange checks both directions, a new rounded rectangle edit, layered ZIP TIFF and rasterization. The SDL dummy test exercises creation, editing, undo/redo, rasterization and conversion.
- **Pattern fills and strokes:** 33 cases include primitives, transparency, independent gradients, dashes, alignment, style transfer and motion through a canvas edge. Four further PSD placement edits exercise linked and unlinked rotation, opposite quarter turns, fractional phase and shrinking to 11%. The native clipboard test covers a non-power-of-two canvas, resize, independent paints, aborting an unresolved pattern and exact PSD cache retention. The SDL dummy test changes both paints, compares the preview and committed image, then undoes.
- The pinned PhotoCraft exporter omits `vstk` for plain unstroked pattern shapes and its reader reclassifies them as masked fills. OpenShop exports a disabled stroke record in that case. The oracle checks that PhotoCraft opens the OpenShop file as a shape and compares its paint to the original command result where PhotoCraft cannot reopen its own file as a shape. Pattern references use the document table. Missing tiles are rejected, not replaced with solid paint.
- At exact repeating scales a small tile can reuse up to 1 MiB of filtered samples per paint before coverage and opacity. A 2048x1536 Paper Noise ellipse (50%), Weave stroke (200%), translation and PNG export took 775.0 vs 1619.6 ms on this Mac with identical PNG bytes (median of five alternating trials after warmup, `TEXTURE=1 python3 port/bench_shape.py ./openshopblood`). This does not measure arbitrary rotations.
- Fifteen arrow fixtures cover either or both ends, signed concavity, overlapping heads, zero shaft weight, rotation, reflection, independent axial scaling and shear. For all 14 still-live lines, PhotoCraft edits the OpenShop export and OpenShop edits the PhotoCraft export, then reopens layered ZIP TIFF. Shear intentionally leaves an editable path. Head dimensions below 1 px are not reliable across PSD: PhotoCraft substitutes defaults on read. The SDL test sets both heads, changes all three controls, applies and undoes the layer (`test-artifacts/arrow.bmp`).
- **Live strokes:** 41 additional cases check solid RGB8 paint, all three alignments, caps and joins, miter fallback, dashes, offsets, alpha, disabled fills, removal and style transfer. The pinned engine checks `shape.info` stroke fields after opening OpenShop PSDs. Both editors then change the stroke colour and width; OpenShop reopens a layered ZIP TIFF and rasterizes before comparison. The SDL dummy test verifies preview vs applied composite, cancel, style clipboard, undo and redo (`test-artifacts/outline.bmp`). These are not physical desktop tests.
- The stroke mesh uses one nonzero winding component, limited to 4,096 polygons, 100,000 vertices and 200,000 dash steps plus the normal scanline work budget. Excessive geometry is rejected rather than partially painted. A stroked layer caches straight RGBA instead of permanent fill and stroke planes. Centered unfilled strokes skip fill rasterization. Mac benchmark (`OUTLINE=1`): 2048x1536 dashed ellipse, 12 width/offset edits and PNG export, 281.9 to 230.9 ms median of five alternating runs after warmup vs initial implementation, byte-identical PNG.
- **Align Edges:** 35 cases exercise whole-shape fitting, including negative and half-pixel positions, subpixel widths, open paths and caps, inner/outer strokes, dashes, gradients, compound additions and style paste. Checks the PSD `sn2P` flag independently of stroke adjustment and compares edited TIFF pixels. A native test verifies the fractional anchor and original composite after a PSD round-trip and disabling alignment. This does not test interactive pointer snapping.
- On this Mac, 12 aligned rounded-rectangle geometry edits at 2048x1536 plus PNG export took 501.7 vs 740.1 ms with the initial implementation (median of five alternating runs after warm-up, identical PNG). Solid fills skip stroke blending; when measuring strokes only bounds are retained, not a second mesh. Reproduce the solid fill workload with `ALIGNED=1 python3 port/bench_shape.py ./openshopblood`.
- **Shape gradients:** 33 cases cover five styles, layer and canvas alignment, aspect ratio, scale, offsets, dither, reversal, opacity, midpoints, a hard edge, stop order and edit, gradient strokes, clipboard and conversion to solid. Metadata on PhotoCraft import of OpenShop files is compared with PhotoCraft reopening its own export (PSD quantizes positions and midpoints). After exchanging PSDs, 32 cases edit a stop; the solid conversion control has no stop. The harness also changes stroke width/opacity, moves, reopens layered ZIP TIFF and rasterizes. SDL exercises a three-stop preview, two opacity stops, cancel, apply and undo/redo (`test-artifacts/gradient.bmp`).
- RGB8 gradient limits: up to 1,024 source stops per list and 2,048 imported stops for expanded holds. No Photoshop noise. Shape scripts still use Classic interpolation. Standalone fills support Classic, Linear light, Perceptual, Smooth and Stripes. Stripes reopens as Classic with expanded stops, not as a named method. No CMYK ink preservation or multi-layer targeting. PSD stores one opacity curve: explicit opacity stops take precedence over individual colour alpha on export. Locations round to 4096ths and midpoints to whole percent; very close stops can coalesce.
- On this Mac, 12 alternating horizontal/vertical linear fill edits on a 2048x1536 rounded rectangle and PNG export took 236.1 vs 540.2 ms median of five alternating runs after warmup, identical PNG. The fast path verifies identical endpoint positions at f32 precision before reusing a row or column of samples. Not a general gradient performance claim.
- Live primitive PSD metadata is limited to matching rectangles, ellipses and lines with or without arrowheads. Other shapes reopen as editable paths, not parametric stars or polygons. No non-normal stroke blending. Larger feather radii use a Gaussian rather than PhotoCraft's cosine approximation: the 12 px test has 111 selection samples differing by one byte before tracing. These tests do not establish general shape parity.
- Mac `port/bench_shape.py`: 2048x1536 rounded rectangle, 12 edits and PNG export, 322.7 to 164.8 ms median of five alternating runs after warmup, identical PNG bytes. Compared to the initial shape implementation before signed edge accumulation, the solid compositing fast path and deferred batch redraws. Not interactive latency or a comparison with PhotoCraft.

## Color Range (RGB8, sRGB)

- `port/check_range.py`: 186/186 exported 256x256 GRAY8 masks matched the
  pinned engine byte-for-byte. Covers the six hue presets, three tonal
  presets, skin tones, sampled colors, ordered plus/minus clicks, fixed RGB
  inputs, localization, transparent pixels, active layer vs composite,
  inversion, no prior selection, full and soft masks, and all four modes.
  The SDL test samples the image, edits sample order by undoing a click,
  changes range, compares previews, cancels, commits, undoes and redoes.
- The sRGB matrix uses the pinned craft-cms D50 coefficients. Samples
  and pixels share the same Lab8 quantization. Normal raster stacks keep
  floating-point samples until evaluation. More complex stacks use the
  display composite. Arbitrary ICC transforms and non-RGB8 documents
  are not covered. Detect Faces is rejected
  as in the reference.
- `port/bench_modify.py --range`: a 2048x1536 tiled color grid, two points,
  fuzziness 54, active-layer sampling, layer mask and PNG export took
  552.9 ms before vs 361.0 ms after the byte transfer-curve lookup and
  cube-root refinement on Apple Silicon. Median of five timed runs per
  Blood build after warmup in alternating order; identical PNG output.

## Proof Colors, Proof Setup and Gamut Warning

- `port/check_proof.py` checks 248 RGB8 previews against the pinned engine's
  display LUT sampled with craft-cms on the CPU. It compares all RGBA bytes
  and command replies and checks ordinary exports against the unchanged input.
  Cases cover ten profiles across four intents, BPC and paper settings,
  eight simulations, warning combinations and state changes. SDL tests
  exercise setup, cancellation, comparison and per-document state.
- Blood interpolates the selected 33³ display table on device. Warning
  coverage must exceed 50% after trilinear interpolation. Tests assume
  sRGB input and monitor, not GPU readback, HDR, custom profiles or a
  floating-point canvas. The preview uses the rounded RGB8 composite.
- `port/bench_proof.py`: caching sampled colors with a float fallback for
  rounding boundaries reduced median load-to-preview time from 164.2 to
  142.3 ms on Apple Silicon. Five alternating runs per build after warmup,
  identical PNGs. This 2048x1536 image repeats one row of 2048 colors;
  it measures cache reuse, not general photo performance.

- The 186 Color Range cases include 24 Out of Gamut masks. Six also compare
  `view.gamutWarning` replies with the pinned session at thresholds 1, 4, 7.5,
  12, 20 and 40, including warning off. Counts, fractions, profile, threshold
  and toggle state must match exactly. SDL tests exercise the menu and
  shortcut and check that rendering the warning leaves the composite intact.
- `port/gamut_oracle.rs` samples the built-in sRGB to Coated CMYK proof
  round trip at the 33x33x33 grid nodes used by craft-cms. Blood performs
  tetrahedral interpolation and the Delta E76 threshold test on device.
  Other built-in targets use separate distance grids from the pinned engine.

## Rectangular, elliptical and single-line marquees

- `port/check_marquee.py` compares 332 exported 256x256 GRAY8 PSD masks
  and 668 command replies with pinned PhotoCraft. Includes all dimensions
  from 1x1 to 7x7, clipped ellipses, thin shapes, hard edges, four combine
  modes, feathering, rows, columns, All, Inverse and Deselect. Where the
  result could be empty, both scripts add a final marker pixel to carry
  the mask through PSD; replies are checked before and after that marker.
- PhotoCraft quantizes ellipse coverage before blurring. Unfeathered
  subtraction multiplies by the inverse coverage; feathered subtraction
  subtracts coverage with a floor of zero, even at a 0.05 px radius.
- The SDL test covers reverse drag, live outline, ellipse addition,
  cancellation, moving and nudging an outline, line intersection and
  deselection, inverse, undo and redo. Preview shows geometry, not a
  feathered mask. No general pasteboard persistence, artboard-specific Select All,
  snapping, fixed-size/ratio styles or floating-pixel drag parity claim.
- `port/bench_modify.py --marquee`: ten nested ellipses alternating Add
  and Subtract, 2048x1536 through layer mask and PNG export. Checking
  row spans before sampling curved edges reduced Apple Silicon median
  from 545.7 to 461.2 ms (five alternating runs per build after warmup,
  identical PNG).

## Raster layer Warp (RGB8)

- `port/check_layer_warp.py` checks 73 workflows against pinned
  `edit.transform.warp`. It compares the command's changed flag and
  rectangle after identifying the same target by PSD record position
  (PhotoCraft allocates fresh IDs on import). The 219 image checks compare
  the direct render and both directions of PSD interchange to PhotoCraft's
  render, within one premultiplied RGBA level at 256x256.
- Covers 15 presets, Cylinder, folded and multi-patch meshes, nearest,
  bilinear and bicubic choices, partial frames, feathered selection lifts,
  converting the moved selection to a mask, and linked and unlinked masks
  with both default values. The SDL self-test drags and cancels a custom
  pin, then previews, commits, undoes and redoes an Arc with a selection.
- For folded meshes the renderer orders sheets by orientation and vertex
  displacement, samples premultiplied color, then composites bottom to top.
  A bound on the mesh derivatives lets one-to-one maps bypass the stacks.
  On Apple Silicon, `port/bench_modify.py --layer-warp` (50% Flag on a
  translucent 2048x1536 layer through PNG export) took 314.1 ms median
  versus 328.9 ms before optimization. Five alternating runs per build
  after warmup, identical PNG.
- Limits: canvas-sized raster storage, no retained off-canvas raster data,
  no incoming pasteboard selection, protected or vector-masked layers,
  or shape warping. Type uses Warp Text. Smart Objects use a separate source-space
  workflow below. Complex folds are bounded by scan work, 128 sheets
  per pixel and 4,194,304 hits per strip. Other depths and native
  PhotoCraft document persistence are unverified.

## Transform Selection (GRAY8)

- `port/check_transform_selection.py` compares 243 exported PSD mask planes
  byte for byte with the pinned engine and checks 420 command replies,
  including bounds outside the canvas. Inputs include a soft path mask,
  a solid rectangle and an ellipse. Cases cover fractional translation,
  flips, scale, rotation, skew, named and numeric pivots, affine matrices,
  perspective quads, nearest, bilinear and bicubic sampling, the three
  bicubic aliases and trips entirely off the canvas and back. A separate
  before/after PNG comparison checks that layer pixels are unchanged.
- `port/check_warp.py` compares 133 additional PSD mask planes and 201
  replies to the same engine. Cases include all 15 presets, both axes,
  distortion, fractional frames, cylinders, custom and multi-patch meshes,
  folds, strong compression, identity and off-canvas movement.
- The SDL workflow tests the menu, corner scaling, cancellation, translation,
  rotation, interpolation, perspective, commit, undo and redo. The bounding
  frame moves during the drag; the mask preview updates on release. Warp
  tests cancel a vertical arc and commit and undo a custom pin drag.
- The Blood transform keeps a separate plane for coverage outside the
  canvas, with storage proportional to the transformed region rather than
  distance moved. This applies to subsequent transforms, not arbitrary
  selection operations or file persistence. The desktop mesh editor supports
  horizontal, vertical and crosswise midpoint splits. Transform Selection
  changes only the mask. Horizon-crossing quads are unsupported. Warp rendering
  caps triangle scan work at 256 times output area plus 65,536 pixels.
  Source and result regions are limited to
  67,108,864 pixels each; allocation limits differ from PhotoCraft.
- `port/bench_modify.py --warp`: Flag at 50% on a 1827x1326 ellipse through
  PNG export. Tighter triangle scans and constant bilinear neighborhoods
  reduced median time from 491.0 to 372.9 ms on Apple Silicon, identical
  PNG, five alternating runs per build after warmup.
- `port/bench_modify.py --outline`: four integer shifts of a 1827x1326
  elliptical selection on a 2048x1536 image through mask and PNG export.
  Direct copies reduced median time from 360.0 to 256.6 ms on Apple Silicon,
  identical PNG, five alternating runs per build after warmup.

## Lasso and Polygonal Lasso

- `port/check_lasso.py` compares 236 exported 256x256 GRAY8 PSD masks and
  247 command replies with the pinned engine. Includes doubled windings,
  self-intersections, fractional corners, canvas crossings, 720-point
  contours, smoothing on/off, all four selection modes, weak coverage,
  two-point polygons and feather radii from 0.2 to 250 px. The engine
  reads the same starting mask, not the candidate's final selection.
- The SDL test draws freehand, cancels a polygon, removes a vertex, adds
  and subtracts polygons, closes by click and Enter, undoes and redoes.
  Only the canvas region is stored. Pasteboard selections, custom history
  labels and exact pointer sampling outside the canvas remain gaps.
- `port/bench_modify.py --lasso` on Apple Silicon: median 1029.2 ms before
  versus 461.6 ms after switching dense rows to sliding Fourier sums.
  2048x1536 image, 1440 vertices and 64 px feather through layer mask and
  PNG export, five alternating runs per build after warmup, identical PNG.

## Magic Wand (RGB8)

- `port/check_wand.py` compares 250 exported PSD mask planes with the pinned
  engine's `select.magicWand` results, byte-exact at 256x256. Cases include
  active layer vs composite, partial and zero alpha, fractional coordinates
  and tolerance, all seven sample sizes, four selection modes, anti-aliasing,
  connectivity, soft input and chained operations. Native tests also check
  empty results, group refusal and fringe behavior for all 512 binary 3x3
  patterns. The SDL smoke test clicks separate objects, changes sampling and
  tolerance, adds and subtracts, undoes, and switches to global matching.
- The contiguous span fill tags candidate fringe pixels while traversing
  adjacent rows, avoiding a full-image neighborhood search. On Apple Silicon
  `port/bench_modify.py --wand` went from 403.0 to 223.8 ms for 12 contiguous
  picks on a 2048x1536 RGB image including PNG load, layer mask and export.
  Five timed runs per Blood build after warmup, alternating order, identical
  PNG bytes. Sampling a normal raster stack converts directly into a 4-byte
  RGBA sample buffer without keeping a second 8-byte color plane.
- Not verified for complex layer composites, targeted channel views, Quick
  Mask, isolated mask display, or non-RGB8 modes.

## Select > Grow and Similar

- `port/check_match.py`: 198/198 GRAY8 masks byte-exact against pinned
  engine-core. The Rust session takes the seed from a PSD layer mask and
  removes that mask before sampling. The 256x256 fixtures include adjacent
  and disconnected colors, alpha, transparency, gradients, soft selections,
  single and multiple seeds, fractional tolerance, both sampling sources
  and chained commands. The SDL test previews connected vs disconnected
  matches, changes tolerance, samples all layers, applies and undoes.
- Native Blood uses a binary spatial index over four channels. For normal
  raster stacks, Sample All Layers retains fractional colors at 1/255 of
  a byte level. More complex stacks (e.g. clipping, effects, groups and
  non-normal blends) use the display composite. These and high-depth
  documents are not verified against PhotoCraft's floating-point renderer.
- `port/bench_modify.py --similar`: on Apple Silicon, adding a bounded
  sample cache took a repeated-palette 2048x1536 workflow from 544.0 to
  400.9 ms (median of five alternating runs per build after warmup,
  including PNG load, Similar, layer mask and PNG export). Resulting PNGs
  were identical. The speedup is specific to repeated colors.

## Select > Modify

- `port/check_modify.py` compares 232 exported PSD selection masks at 256x256
  against the pinned engine session starting from identical GRAY8 coverage.
  Inputs include full canvas, interior and edge rectangles, holes, disconnected
  regions and soft masks. Tests include fractional and maximum radii, canvas
  bounds and chained operations. 208 masks matched byte-for-byte, including
  all standalone Expand, Contract and Smooth cases. The remaining Border and
  Feather workflows differed by at most one gray level.
- The desktop smoke test exercises preview, cancel, commit, undo and redo.
  This is not coverage of every selection tool or named selection storage.
- `port/bench_modify.py` measured 1028.8 ms before vs 454.1 ms after skipping
  repeated column samples and fast-pathing black/white majorities in the soft
  median. Apple Silicon, five timed runs per binary after warmup, alternating
  order, median wall time. Includes loading a 2048x1536 PNG, selecting a
  rectangle with an elliptical hole, 10 px feather, 40 px smooth, layer mask
  and PNG export. Output bytes matched. This compares two Blood builds, not
  PhotoCraft; dense noise offers fewer repeated samples.

## Layer masks

**RGB8 pixel masks, partial.** `port/check_masks.py` builds the pinned PhotoCraft **engine-core** command runner in a separate checkout. It imports the same two-layer PSD, executes the mask commands and reads raw alpha and mask values, flags and CPU-rendered alpha. OpenShop's PSD layers are inspected with psd-tools and its PNG alpha with Pillow. This checks more than the flattened preview.

- Twelve steps match exactly on the 256×256 fixture: From Transparency, unlink, disable, copy, hide top, Apply, Reveal Selection, Hide Selection, Reveal All, Hide All, Delete and transfer. Orthogonal ramps cover all 65,536 byte alpha/coverage pairs when applying a disabled mask. PhotoCraft's exported PSD also survives an OpenShop enable edit, layered TIFF and PSD with both unlinked masks intact.
- Native tests cover inherited locks, Background conversion, fractional selection coverage, group transfers, replacement refusal, linked movement, Smart Object translation and scaling. The dummy SDL test checks menu actions, selection recovery on undo, redo, cancelling and committing a brush stroke, unlink, Alt-drag, Shift-click and Apply. See `test-artifacts/layer-mask.bmp`. These are internal tests, not reference comparisons.
- In-place mask inversion removes one full-size scratch canvas (3 MiB at 1024×768). On this Mac, opening a layered PSD, inverting a gradient mask 19 times and saving PNG took 163.1 ms vs 186.8 ms with the scratch-canvas implementation. Median of five alternating runs after warm-up, identical final RGB. Reproduce with `port/bench_fill.py --mask` and paths to both executables.
- `port/check_feather.py` runs the pinned engine with Density and Feather, including a corner touching the canvas, a one-pixel line, noise, fractional edges, a 1,000 px feather and Apply with a disabled mask. Eleven 256×256 grids match within one alpha level. The partial-alpha grid also matches OpenShop's baked result exactly. The original mask plane stays byte-identical. PhotoCraft reads the parameters written by OpenShop; a return PSD edited via layered ZIP TIFF retains the new density and upstream feather. Reset replaces coverage with white, retaining both parameters.
- The mask cache stores one floating-point plane per feathered mask, counted in the layer budget. It is rebuilt from raw pixels on undo and excluded from serialized files. Local brush edits recompute the affected rectangle with a blur margin. Native tests compare this cache against full recomputation. The SDL test covers slider drag, keyboard edits, cancellation, single-step undo/redo and Reset Mask (`test-artifacts/mask-properties.bmp`).
- On this Mac, a 1024×768 PSD open, 6.5 px feather, 19 short strokes and PNG export took 191.4 ms vs 290.1 ms with full-canvas brush and blur passes (median of five alternating runs after warm-up; identical final RGB). See `port/bench_fill.py --feather`.
- Scope: one targeted layer, numeric IDs, canvas-sized pixel masks. No multi-selection command dispatch, off-canvas pixel retention, or independent lock controls. The mask brush uses a round tip with opacity and selection coverage. Mask brush dynamics, transform resampling, mixed locks, higher depths and PSD real user mask channels are not verified against PhotoCraft.

## Vector masks

**RGB8 layer paths, partial.** `port/check_vector.py` executes 14 steps in both editors. Reveal/Hide All, a fractional rectangle, cubic controls, combine/intersect/exclude/subtract, disabling, inversion, unlinking, density, feather, a second pixel mask and rasterization match the PhotoCraft CPU renderer to within one alpha level per pixel on 256×256 grids. The reference also reads the paths, flags and vector properties from OpenShop PSDs. A PhotoCraft PSD returns through a density edit and layered ZIP TIFF to PSD with both mask parameter sets.

- The SDL dummy driver draws and reshapes an ellipse, cancels a density preview, commits and undoes/redoes feather and rasterizes. See `test-artifacts/vector-mask.bmp`. Native tests include unlinked paths, Smart Object placement, resizing, duplication, transfers, winding and damaged PSD records. These are internal checks, not external transform comparisons.
- One budgeted float plane per vector mask caches uninverted coverage. Density, invert, enable and link changes reuse it; history retains knots rather than coverage. On the test Mac, PSD open + 20 inversions of a 6.5 px feathered path + PNG export at 1024×768 took 164.7 ms vs 351.8 ms with repeated rasterization (median of five alternating runs after warm-up, identical final RGB; `port/bench_fill.py --vector`).
- Limits: Draw arbitrary contours in Select > Paths, then use Vector Mask. Perspective maps cubic controls, not rational curves. Even-odd uses a private `osVe` record; other readers may use nonzero winding. External coverage is not established for general self-intersections, joins, clipping stacks, complex PSD variants or high-bit-depth surfaces. Import and editing bound path counts, flattened segments and intersection work.

## Document paths

**Partial.** `port/check_paths.py` drives the pinned engine with a curved work path, a named cutout with a second contour, an open path, an affine quad, individual anchor moves, a clipping-path rename and deletion. PhotoCraft reads OpenShop's PSDs and compares path geometry and flags at two checkpoints. In the return direction a Unicode saved name is renamed and passed through layered ZIP TIFF to PSD. The test checks raw work and saved path records, 16.16 clipping flatness and removal of the clipping reference on delete.

- Make Work Path: `port/check_trace.py` compares 12 identical GRAY8 inputs including touching islands, holes, canvas edges and feathered curves. All 150 knots match the pinned engine's PSD anchor and control coordinates within one fixed-point unit, with matching linkage and subpath operations. After reopening the PSD, selection coverage matches within one byte. Moving and naming an upstream trace through layered ZIP TIFF retains exact translated coordinates. This tests tracing, not equivalence of the tools that made the inputs.
- The SDL test checks preview, tolerance, cancel, commit, undo and redo (`test-artifacts/trace.bmp`). The preview reuses sampled loops. Native tests count boundary crossings for all 511 nonempty binary 3×3 masks. Tracing is canvas-bound and limited to 2 million crossings, fewer than 262,144 per loop, 4096 contours, 65,535 knots per contour and 100,000 total. The UI refuses empty outlines.
- Skipping redundant curve fits reduced the median of five traces and a PSD save at 2048×1536 from 353.8 to 185.2 ms on the test Mac (five alternating trials per build after warm-up, identical PSD bytes, `port/bench_trace.py`). This is not a comparison with PhotoCraft.
- Stroke Path: 40 independent 256×256 cases in `port/check_stroke.py` match PhotoCraft engine-paint within one byte per RGBA channel, including seven mask grids within one gray level. Cases include straight open and curved Pencil tips, tiny and soft round brushes, fractional opacity, subpath filtering, off-canvas geometry, erasing, strokes over partial alpha and selection clipping. A stroked mask, source pixels and path survive layered ZIP TIFF to PSD exactly. SDL tests cover brush undo/redo and Pencil and Eraser on a mask (`test-artifacts/stroke.bmp`).
- Scope: RGB8 default round tips, not custom presets, channel painting or pressure-driven size/flow. With default dynamics, simulated pressure changes the Pencil edge rule but does not taper brush size. Mask strokes round gray levels rather than reproducing the point-seeded dither. Limits per command: 262,144 flattened pieces, one million dabs and 500 million estimated dab pixel visits.
- The renderer bins dabs in path order and reuses a single 64×64 coverage plane (16 KiB instead of 12 MiB at 2048×1536, excluding bins and dab positions). Batch geometry edits defer display compositing until the next editor operation. Twelve strokes, translations and a PNG save took 195.4 vs 230.9 ms with full-canvas coverage and eager compositing (Mac, five alternating trials per build after warm-up, byte-identical PNG, `port/bench_stroke.py`).
- Nine Make Selection cases (including anti-alias off, fractional and wide feather, single subpath, add/subtract/intersect) and three vector mask grids match the engine within one alpha level at 256×256. Three path fills, including feathered white and a selection-limited Multiply fill, match editable layer pixels within one RGBA level. These do not test all modes, alpha locks or indexed colour.
- The SDL dummy test draws and closes a Pen path, saves and clips it, subtracts an ellipse, loads the selection, uses undo/redo, makes a vector mask and undoes deletion. See `test-artifacts/paths.bmp`. Native tests cover malformed resources, negative coordinates, transforms, transparency, locks, history, resize and a direct Gaussian comparison.
- The selection feather integrates constant runs against a Gaussian cumulative distribution, uses a kernel lookup for singleton runs, and accumulates each line contiguously. On a loaded test Mac the 1024×768, 48 px feather workflow in `port/bench_paths.py` took 482.7 vs 949.4 ms before the line/kernel optimization (five alternating timed runs per build after warm-up, identical exported alpha). Absolute timings varied under load.
- PSD and TIFF tag 34377 use resources 1025, 2000–2997 and 2999. Layered files also carry Unicode names in `pths`. Untouched path records are retained. The editor bounds names to 255 UTF-8 bytes and uses canvas-sized selection storage. Unverified or missing: arbitrary legacy encodings and descriptor variants, off-canvas selection retention, even-odd document-path interchange, warp meshes, specialty stroke tools, symmetry and history fills. The desktop clipping action uses default flatness; the batch action accepts 0–100.

## Advanced blending

**FILE-215-16, partial.** Native Blood now supports Gray and RGB Blend If ranges on both sides, RGB channel exclusions and blending clipped layers individually or as a group. The RGB8 rules follow PhotoCraft's `doc/src/blend_if.rs` and `compose/src/{composite,content,advanced}.rs`: split ramps count both endpoints, ranges multiply, and excluded channels retain backdrop colour at the result's alpha. A fully opaque tile with ranges or channel restrictions must not hide lower layers.

- `port/check_ranges.py` feeds PSDs into the pinned importer and compares the editor with `photocraft_compose::render_bands`, not with the PSD preview. Ten 256×256 grids (hard and split points, overlapping ramps, combinations of channels, and Multiply bases with varying alpha and Screen clips) match within one RGB level on opaque backdrops. PhotoCraft then changes an underlying range, exclusions and grouping. OpenShop edits another range and saves via layered ZIP TIFF. psd-tools verifies both edits and the `brst` and `clbl` records.
- `make test test-ui` covers pass-through groups, transparency, masked coverage, a clipping toggle, split dragging, keyboard edits, live preview, cancellation, single-step undo and redo. The UI uses dummy SDL; see `test-artifacts/blending.bmp`.
- Batch scope: active layer, list of named RGB/gray entries, integer levels, numeric OpenShop blend IDs, `resetBlendIf` instead of null. Not a full PhotoCraft command parser. No interior effects grouping or mask-hides-effects rendering. The comparison does not prove exact results for arbitrary stacks, deep groups, text gamma or high-depth documents.

**Knockout, RGB8.** Shallow and Deep remove the backdrop according to shape and mask, independently of Fill. Opacity fades the combined cut and paint. The flat compositor reads the protected Background directly even when fully covered. Groups reuse isolated pixels within a render so nested pass-through shapes need not recursively double their work.

- `port/check_knockout.py` compares 20 grids of 256×256 pixels with the pinned CPU renderer, within one premultiplied RGBA level. Cases cover transparency, a protected gradient, nonzero Fill, Transparency Shapes off, pass-through and isolated groups, both clipping policies, and knockout applied to a group or three nested pass-through groups. It then checks an upstream PSD edit through OpenShop, layered TIFF and PSD (`knko`, `lspf`, Fill and Opacity).
- Blood tests additionally exercise adjustment layers, mask coverage at tile boundaries, malformed modes, duplication, snapshots and flattening. The dummy SDL test locks the Background and checks preview, cancel, commit, undo, redo and unlock (`test-artifacts/knockout.bmp`). These are internal checks, not reference comparisons.
- Imported protection flags are preserved but exposed as a single lock; unlocking clears them. An opaque locked bottom raster is written without a transparency plane. This is not parity for independent Photoshop lock controls. Clipped pass-through groups, mixed effects, higher precision and arbitrary blend combinations remain unverified.
- Local macOS benchmark: opening a 1024×768 three-layer PSD, changing knockout opacity 19 times and saving PNG took a median 197.1 ms tiled vs 429.6 ms on the initial general path. Five alternating measured runs per binary after warm-up; identical final RGB. This measures the whole scripted job, not frame time or other hardware.

## Layer Fill

PhotoCraft's `color/src/blend.rs::blend_rgb_fill_with`, `compose/src/psblend.rs::composite_fill` and `compose/src/composite.rs::blend_layer_into` distinguish Fill from Opacity in Color Burn, Linear Burn, Color Dodge, Linear Dodge, Vivid Light, Linear Light, Hard Mix and Difference. With Transparency Shapes Layer off, the source pixel's own alpha scales Fill, while masks still control coverage. The other modes use Fill as coverage. Whole percentages are used in the UI; untouched PSD Fill bytes are preserved.

- `port/check_fill.py` imports OpenShop's two-layer PSDs into the pinned PhotoCraft build and renders them using `photocraft_compose::render_bands`. For all eight modes at 1%, 50%, 99% Fill, 256×256 colour grids with opaque and varying-alpha sources (Transparency Shapes on and off) agree to one RGB level over opaque backdrops. PhotoCraft exports a non-percentage-aligned Fill of 73/255. After OpenShop edits Opacity to 60% and saves via layered TIFF, psd-tools verifies `iOpa`, `tsly` and Opacity in the resulting PSD.
- Blood tests exercise mask coverage, copying, undo, merge and compositing paths. The dummy desktop test clicks the Fill slider and Transparency Shapes control and undoes both changes. These checks don't establish parity for text gamma, partially transparent backdrops, layer styles, vector strokes, Blend If or high-depth workflows.
- The tiled compositor skips covered layers only under fully opaque, unmasked Normal tiles at full Fill and Opacity. The development Mac took 442 ms versus 1,371 ms before this change (five-run median after warm-up, 1024×768, 12 layers, 75% covered, open + 19 Fill changes + PNG save, identical final RGB). This is a specific occlusion case, not a general speedup. Reproduce with `python3 port/bench_fill.py /path/to/pre-optimization-build ./openshopblood` using two binaries that support Fill.

## Desktop workflow coverage

These are partial implementations, not completed scorecard rows. `make test test-ui` exercises tab switching and reordering, native-size PNG opening, undo isolation, zoom, copy/paste, duplicate/delete drops, stamping and close confirmation in the SDL shell.

| Reference | Implemented | Still missing or unverified |
| --- | --- | --- |
| UI-217-6 | Multiple documents, tab overflow, reorder, cycle and close | Context menu, reveal, close all |
| UI-217-14 | Scrolling layer rows, miniature raster thumbnails, blend cycling, duplicate/delete and cross-tab drops | Effect rows, drag into groups |
| UI-217-18 | Pointer-anchored Alt+wheel zoom with a 1.1 step | Native device and trackpad behavior |
| UI-217-22 | Stamp visible and stamp down | Multiple selected source layers |
| UI-217-23 | Internal layer/group clipboard with masks and selection coverage | System layer clipboard interchange and profiles |

The stack allows up to 1,024 nodes, 64 group levels and 1,023 UTF-8 bytes per name. Canvas and aggregate plane limits are 67,108,864 and 134,217,728 pixels respectively. Tests exercise 128 layers, not the maximum. History uses RLE when smaller than raw storage and targets 256 MiB of plane payload per undo/redo queue, retaining at least one entry. This is not a total memory bound. Inactive tabs still own their documents.

## Smart Filters

**FILE-215-2, FILE-215-3 and FILE-215-5, partial.** Reference: PhotoCraft `engine-core/src/cmd/smart_cmds/{filters,rendering}.rs` and `io/src/smart_map`. The Blood editor applies up to 64 stages in insertion order, blends each stage against its input, then mixes with the unfiltered placement through one document-space mask. Brush strokes cache the two rendered endpoints until release instead of re-decoding the embedded file and re-running the stack at each dab.

- Mapped batch IDs: Invert (1), Box Blur (2), Gaussian Blur (3), Motion Blur (4), Sharpen (5), Unsharp Mask (6), Emboss (7), Find Edges (8), Mosaic (9), Add Noise (10), Median (11), Oil Paint (14), Solarize (16), High Pass (17), Sharpen More (18), Smart Sharpen (19), Radial Blur (20), Surface Blur (21), Smart Blur (22), Average (23), Blur (24), Blur More (25), Shape Blur (26), Lens Blur (27), Tilt-Shift (28), Iris Blur (29), Field Blur (30), Path Blur (31) and Spin Blur (32), the last seven with private settings. Distortions: ZigZag (33), Shear (34, private settings), Displace (35, needs a map), Twirl (36), Pinch (37), Spherize (38), Polar Coordinates (39), Ripple (40) and Wave (41). Also Dust & Scratches (42), Despeckle (43), Sharpen Edges (44), Minimum (45), Maximum (46), Offset (47), Custom (48), HSB/HSL (49), De-Interlace (50), NTSC Colors (51), Fragment (52), Facet (53), Color Halftone (54), Crystallize (55), Mezzotint (56), Pointillize (57), Trace Contour (58), Diffuse (59), Wind (60), Tiles (61), Extrude (62), Clouds (63), Difference Clouds (64), Fibers (65), Lens Flare (66), Relight (67), Lighting Effects (68), Reduce Noise (69), Color to Alpha (70), Filter Gallery (71). Median takes radii 1–500 and Mosaic 2–200. Named commands support fractional Motion Blur distances (1–2000 px), High Pass and Unsharp Mask radii (0.1–1000 px), Unsharp amounts (1–500%) and thresholds (0–255).
- Stylize: Emboss samples the luminance difference along the light
  vector at the selected height. Find Edges uses a rolling three-column
  Sobel window with byte-level gradients. Solarize flips each RGB8
  channel above 127, leaving alpha unchanged. Trace Contour ignores
  transparent neighbors, reads across selection boundaries and includes
  the RGB8 Upper white-edge rule. PSD classes are `Embs`, `FndE`, `Slrz`
  and `TrcC`. `port/check_fx_stylize.py` covers 129 RGB8 workflows with
  live vs serialized fractional settings, selections, per-channel ramps,
  masked objects, filter edits, PSD interchange and layered TIFF reloads.
  This does not verify Lab, CMYK, high-depth or off-canvas filtering.
- Seeded Stylize: `filter.stylize.diffuse` accepts `mode` (normal,
  darkenOnly, lightenOnly, anisotropic); `filter.stylize.wind` accepts
  `method` (wind, blast, stagger) and `direction` (fromRight, fromLeft).
  Both take an optional u32 seed. Standard PSD classes `Dfs ` and `Wnd `
  omit the seed; editing after reload uses zero. Wind and Blast scatter
  streaks from brightness drops, resolving equal gains nearest first.
  Stagger prepends each rotated suffix and appends the remainder in
  linear time per row. `port/check_fx_wind.py` checks 138 RGB8 workflows
  against the pin, including equal-brightness runs, transparent edges,
  selections, Smart Filter edits, masks, PSD exchange and layered TIFF.
  This does not verify non-RGB modes, higher depths or off-canvas layers.
- Tiles: `filter.stylize.tiles` takes count and maxOffset (1–99), fill
  (background, foreground, inverse, unaltered), foreground, background
  and a u32 seed. The raster selection anchors the grid. Blood draws in
  row-major order, correcting each edge against the reference f32 pixel
  center test rather than searching nine candidates per pixel. `Tls `
  preserves the fill and both RGB swatches but drops seed and swatch
  alpha, and rounds maxOffset to a long. `port/check_fx_tiles.py` covers
  112 RGB8 workflows (640 exact premultiplied comparisons), including
  masked and inset objects, narrow selections, fractional offsets,
  color changes, patch/replace, PSD interchange and layered TIFF.
  High-depth, non-RGB and off-canvas behavior remain unverified.
- Filter Gallery: 47 of 47 via the paged desktop picker, `filter.filterGallery`
  and the individual `filter.gallery.<key>` commands. The catalogue matches the pinned order,
  categories, names, commands and parameter descriptions. Selections mask the finished stack of up to 32
  effects. Chrome and Halftone Pattern use PSD GEfc and GEfs for whole
  settings and shared colors, including hidden entries and dot/circle/line
  enums. `port/check_fx_art.py` checks 127 workflows (720 exact images).
  Fractional settings, per-effect colors and effects without an upstream
  PSD mapping use private OpenShop data.
- Sketch: Bas Relief, Chalk & Charcoal, Charcoal, Chrome, Conté Crayon,
  Graphic Pen, Halftone Pattern, Note Paper, Photocopy, Plaster,
  Reticulation, Stamp, Torn Edges and Water Paper. Texturizer shares the
  procedural textures and lighting controls. Photocopy reads the mean of
  the three channels; Water Paper and Texturizer keep full floating RGB
  between effects. A three-row cache reuses height samples.
- Distort: Diffuse Glow, Glass and Ocean Ripple. Displacement reads the
  previous stage with bilinear sampling on the 256-pixel document grid.
  Glass reuses a tile of texture heights for integral sample steps, with
  direct evaluation for fractional steps.
- Texture: Craquelure, Grain (all ten modes), Mosaic Tiles, Patchwork,
  Stained Glass and Texturizer. Craquelure, Mosaic Tiles and Patchwork
  cache the height field. Stained Glass reuses the 24 neighboring sites
  and distances per pane. Compare cached and direct output with
  `--bench-inks` on 1024 x 1024 RGBA.
- Brush Strokes: Accented Edges, Angled Strokes, Crosshatch, Dark Strokes,
  Ink Outlines, Spatter, Sprayed Strokes and Sumi-e. Directional blurs
  use running means. Spatter and stroke sampling use document coordinates.
- Stylize: Glowing Edges fills transparent neighbors one ring at a time
  before measuring per-channel ranges. The two-pass range matches the
  direct rectangular scan, including the asymmetric odd-width window.
  The original alpha mask applies throughout a gallery stack.
- Artistic: Colored Pencil, Dry Brush, Film Grain, Fresco, Neon Glow,
  Paint Daubs, Palette Knife, Plastic Wrap, Poster Edges, Rough Pastels,
  Smudge Stick, Sponge, Underpainting and Watercolor. The Kuwahara filters
  use running box sums to select the lowest-variance quadrant before
  gathering RGB. Tests cover all six Paint Daubs brushes, positive and
  negative Neon Glow sizes and per-stage glow colors.
- Cutout: connected tone bands merge by shared border. The whole reference
  area is traced once through the last Cutout, then antialiased boundaries
  are filled per tile with the halo required by later effects. Cases include
  multi-tile selections, fractional controls, a second Cutout in the same
  stack, and effects before and after tracing. The additional
  `port/check_fx_sketch.py` cases cover RGB8, single-layer Gray8, mixed
  stacks, masks, feather, Last Filter, PSD/TIFF reopen and interpolation
  edits (915 workflows, 4,647 exact images). For stages the pinned exporter
  drops, the edit reference is the live PhotoCraft document. High-depth
  filtering and full interoperability of editable stacks remain outstanding.
- Last Filter: the desktop menu and Ctrl/Cmd+Alt+F repeat committed layer
  filters without reopening a dialog. Batch `filter.lastFilter` replays the
  prior filter parameters, not a Smart Filter edit, and replaces rather than
  inherits layer and target. Numeric OpenShop filters are also repeatable.
  `port/check_fx_repeat.py` checks 185 RGB8 workflows (1,040 exact image
  comparisons), including all 66 named filters on raster and Smart Object
  layers, changed selections, blend settings, PSD and layered TIFF. The
  selected blur, sharpening, mosaic, median, edge and radial distortion
  paths mix feathering before packing. Repeated Average and Median retain
  hidden color from prior stages. This is not full journal/action replay:
  layer masks, partial channel targets and Quick Mask are not covered.
- Color to Alpha: `filter.other.colorToAlpha` removes a hex or normalized
  RGB(A) key (alpha ignored) with transparencyThreshold and opacityThreshold
  in [0,1]. Tested on RGB8 and single-layer Gray8 PSDs. Feathered selection
  edges mix in premultiplied space. Background conversion is undoable;
  ordinary transparency locks block the edit. PSD/TIFF Smart Filter
  settings are OpenShop-private, not PhotoCraft-editable. The pinned
  comparison checks live edits separately from flattened file results
  (130 workflows, 732 exact checks; see `port/check_fx_keycolor.py`).
- Reduce Noise: `filter.noise.reduceNoise` shares cleaned luminance statistics
  across the two color planes. Tile margins depend on the active passes.
  Sharpening weights neighbors by alpha; feathering applies coverage once
  to brightness and twice to color. JPEG block coordinates are document
  relative. Scripts clamp strength to 0–10, preserveDetails above 100 and
  reduceColorNoise below 0; the opposite two bounds are errors.
  `port/check_fx_denoise.py` covers 145 RGB8 workflows (805 comparisons),
  including feathered selections, block boundaries, private settings,
  PSD and layered TIFF. PhotoCraft drops the stage on export, so edits
  are compared to its live engine. Other color modes remain unverified.
- Lighting Effects: `filter.render.lightingEffects` accepts a single spot,
  point or infinite lamp or an ordered `lights` list (OpenShop limit: 4,096).
  The renderer precomputes lamp geometry and uses three height rows for
  RGB, alpha or luminance relief. Flat infinite lighting uses a per-channel
  table for areas of at least 1,024 pixels. `port/check_fx_lighting.py`
  covers 142 RGB8 workflows (838 comparisons), including negative lights,
  selection boundaries, masked placements, multi-light edits and TIFF.
  PhotoCraft drops the editable stage on PSD export; OpenShop stores
  private settings and compares re-edits to the live reference. Non-RGB
  modes and third-party editing of these settings remain unverified.
- Relight: `filter.render.relight` implements angle, elevation, intensity,
  ambient, warmth and softness. Three separable box passes stream luminance
  and coverage through row buffers in 1,024-column slabs. Halo samples
  repeat the canvas edge; transparent pixels contribute no weight.
  `port/check_fx_relight.py` covers 97 RGB8 workflows (547 comparisons),
  including selection-relative softness, empty layers and a 1,091 x 527
  image crossing a slab boundary. PhotoCraft omits the stage on PSD export;
  OpenShop retains private settings and tests re-edits against the live
  engine, separately from the exported appearance. This does not establish
  other color modes, channel targets or third-party editability.
- Lens Flare: `filter.render.lensFlare` supports all four lenses and eight
  measured levels per lens. Between 200% and 300% Movie Prime blends
  linearly; other lenses use PhotoCraft's three-level highlight growth.
  The renderer decodes only the required levels and accumulates light in
  128-row strips. PSD `LnsF` retains off-canvas centers and rounds brightness.
  `port/check_fx_flare.py` covers 177 RGB8 workflows (1,047 comparisons),
  including masks, inset placements, selection-relative geometry, edits
  and layered TIFF. These checks do not cover HDR or other color modes.
- Render: `filter.render.clouds`, `filter.render.differenceClouds` and
  `filter.render.fibers` map to PSD `Clds`, `DfrC` and `Fbrs`. On new commands,
  seed zero requests fresh Clouds or Difference Clouds, but gives repeatable
  Fibers. Signed PSD seeds preserve their bit pattern. Fibers variance and
  strength range from 1 to 64 and round on reload. Raster coordinates use
  the canvas; Smart Filters retain the original placement even when a blur
  expands coverage. Adjacent samples reuse lattice hashes.
  `port/check_fx_render.py` covers 103 RGB8 workflows (589 comparisons),
  including masked blends, selections, inset and empty content, fitted
  noise, TIFF export and PSD replay and editing. This does not establish
  parity for other color modes or arbitrary off-canvas placements.
- Oil Paint: `filter.stylize.oilPaint` and ID 14 use a premultiplied
  intensity tensor, edge-guided strokes, adjustable cleaning and RGB
  relief lighting. Tiles are 256×256 with a settings-dependent halo.
  The older brightness-bucket routine remains for the C checksum benchmark,
  not the desktop filter. OpenShop stores settings in private `OBop`;
  the pinned PhotoCraft exporter warns and omits the stage. For this
  reason `port/check_fx_oil.py` checks OpenShop re-edits against the
  still-live PhotoCraft filter, not a claim of standard editable PSD
  interchange. It covers 79 RGB8 workflows (466 exact premultiplied
  comparisons), including four-tile seams, selections, masks, fractional
  edits, cache and layered TIFF. Non-RGB, higher depth and off-canvas
  filtering are unverified.
- Extrude: `filter.stylize.extrude` supports blocks and pyramids, size
  2–255, depth 1–255, random and levelBased height, solidFrontFaces,
  maskIncompleteBlocks and a u32 seed. Cells use a centered grid, sampled
  alpha-weighted colors and RGB channel means for level-based height.
  Block sweeps clip to the visible interval per scanline, retaining
  row-major tie order. Depth scratch is capped at 1,048,576 f32 entries
  or one row, whichever is larger. Pyramids skip the depth buffer.
  Standard PSD `Extr` stores all controls except seed and rounds size
  and depth. `port/check_fx_extrude.py` covers 149 RGB8 workflows with
  851 exact comparisons, including a 1153×961 multi-strip raster, masked
  and inset Smart Objects, selection edges, edits and PSD/TIFF reloads.
  This does not verify off-canvas layers, high depth or non-RGB modes.
- Seeded Pixelate: Crystallize and Pointillize share nine jittered
  sites per grid cell. Crystallize clamps samples to the reference
  bounds and rounds sizes; Pointillize samples across selection edges
  and limits writes to content expanded by the filter reach. Mezzotint
  implements all ten patterns. The standard `Crst`, `Mztn` and `Pntl`
  descriptors omit seeds, as in the pinned writer. Pointillize writes
  the opaque RGB background via `BckC`. `port/check_fx_cells.py` covers
  140 RGB8 workflows including signed grid coordinates, maximum seed,
  size clamping, Smart Filter edits, translucent paper, PSD interchange
  and layered TIFF. The oracle compares live, cached and re-rendered
  results separately. Last Crystallize size is document-local; cross-tab
  state, recorded actions, mask targets and higher depths are unverified.
- Pixelate: Mosaic averages premultiplied RGB and alpha per selection-
  anchored cell. Fragment takes four alpha-weighted samples four pixels
  away. Facet compares four overlapping 3×3 luminance variances, caching
  three rows of quadrant results. Color Halftone uses a bounded cache
  of five-sample dot radii per screen. Standard PSD classes are `Msc `,
  `Frgm`, `Fct ` and `ClrH`. The latter stores integer radius and angles
  clamped to the PSD ranges, including the fourth angle not used in RGB.
  `port/check_fx_pixel.py` checks RGB8 raster and Smart Filter workflows,
  including transparent pixels, selections, Smart Filter masks, blending,
  stacked edits, PSD interchange and layered TIFF reloads. This does
  not verify other depths, off-canvas extents or native CMYK screens.
- Video: RGB8 De-Interlace counts from the top of the raster selection,
  supports both fields and both reconstruction methods, and uses signed
  four-row interpolation with alpha-limited outer taps and a special
  final row. Its private Smart Filter survives OpenShop PSD/TIFF edits;
  the pinned writer omits it. NTSC Colors uses a gamma table before the
  YIQ chroma test and a standard `NTSC` descriptor. Both run in place
  without a separate source copy when no selection or blend needs one.
  `port/check_fx_video.py` compares 91 workflows including one- through
  six-line selections, wide images, a saturated RGB sweep, Smart Filter
  blending, masks, edits and reloads. Private edits are compared against
  the still-live upstream stack. This does not verify 16-bit, float,
  non-RGB or individual channel targets.
- Custom uses a sparse 5×5 kernel with clamped edges, center substitution
  for transparent neighbors and a weight-dependent RGB8 reciprocal for
  integer settings. HSB/HSL converts between all nine input/output pairs
  and preserves alpha. Both preview and commit on raster and Smart Object
  targets, with in-place Smart Filter editing and undo. Integer Custom
  uses standard `Cstm` settings. The pinned PSD writer omits HSB/HSL
  and fractional Custom settings; OpenShop retains them privately.
  `port/check_fx_custom.py` checks 90 RGB8 workflows, comparing those
  private stages to live reference renders, not claiming PSD editability
  in PhotoCraft. Coverage includes short kernels, selections, masks on
  Smart Filters, parameter edits, blending and PSD/TIFF reloads. This
  does not establish higher-depth, Lab, CMYK or mask-target parity.
- Minimum and Maximum use independent packed RGBA extrema with inverted
  alpha polarity. Hidden colors are excluded; fully transparent pixels
  that stay transparent retain their own RGB. Squareness uses separable
  block prefix/suffix passes with line-sized scratch. Roundness reuses
  horizontal results across equal disc spans. Script radii clamp at 500.
  Offset applies wrap, repeat or transparency to signed 64-bit source
  coordinates before narrowing. Selection clipping follows sampling.
- Raster controls preview these three filters without committing the
  layer; Smart Filter controls update the stack. Square extrema and
  Offset use standard `Mnm `, `Mxm ` and `Ofst` descriptors. Round
  stages use `openShopFiltersV1` because the pinned writer omits them.
  `port/check_fx_other.py` compares 194 RGB8 workflows including live
  reference re-renders for these private stages. This does not establish
  native CMYK polarity, higher-depth or off-canvas layer parity.
- Median and Dust & Scratches use a two-level RGBA histogram. Alternating
  scan directions carry the histogram across rows. Median uses a disc
  with squared radius r(r+1); Dust uses a square and applies the full
  edit at any positive raster selection coverage. Its threshold tests
  RGB jointly and alpha separately. The old square RGB median remains
  in Watercolor and the legacy C checksum, not the Median command.
  `--bench-inks` checks the sliding implementation against a direct
  window rebuild at radius 12 on a 160 x 96 RGBA image.
- Add Noise supports uniform and Gaussian color or monochromatic noise.
  It skips zero alpha and preserves alpha. The PSD writer saturates
  seeds above signed i32 max as upstream. Despeckle and Sharpen Edges
  use fixed Surface Blur and Unsharp Mask settings, respectively.
- `port/check_fx_noise.py` compares 141 RGB8 raster and Smart Filter
  workflows, including PSD descriptors, layered TIFF, edits, mixed
  stacks, masks and selections. This does not verify 16/32-bit,
  multichannel, Lab or CMYK processing or mode-specific refusals.
- Gaussian Blur accepts 0.1–1000 px. Below 1 px a fixed seven-tap
  kernel is fitted to the requested variance. Box Blur preserves the
  entered fractional radius in the descriptor, but clamps it to 1–2000
  for the named command reply and floors the effective window radius.
  Empty raster layers reject Box Blur.
- Twirl and Pinch use the ellipse inscribed in the affected bounds.
  Spherize uses the middle pixel and keeps the first and last samples
  on each affected axis fixed. Polar Coordinates evaluates corners,
  with the noon seam sampling the right edge. Ripple reuses a 99 px
  pattern and tabulates each wave at only 99 phases per axis.
- Wave evaluates its seeded generators per row and column instead of
  per pixel. It accepts sine, triangle and square with wrap or repeat.
  Scripts clamp numeric settings for rendering, retaining the original
  wavelength and amplitude ranges as signed integers on PSD export.
  PSD stores at most 64 generators and the full unsigned seed bit
  pattern. Scaled Wave descriptors are not editable.
- `port/check_fx_ellipse.py` compares 206 RGB8 workflows against the
  pinned engine, including raster selections, alpha, Smart Filter
  edits and masks, PSD settings and re-rendered PSD/TIFF output.
  This does not establish high-depth or native CMYK/Lab parity.
- ZigZag supports all three ripple styles. Shear uses a non-uniform
  Catmull–Rom curve, stable sorting, endpoint clamping and wrap/repeat
  sampling. The desktop draws draggable control points joined by lines.
  Explicit points are limited to 4,096 and 16 KiB JSON. The pinned
  writer omits Shear, so edits compare against the live engine.
- Displace uses the first two RGB8 planes over white. A map can be
  stretched or tiled. Wrap avoids mixing the first and last samples
  across a seam. The tile sampler uses two 256-entry shift tables.
  ZigZag and embedded Displace use standard `ZgZg` and `Dspl` PSD
  descriptors. As upstream, scale, amount and ridges round on export.
  Replacing all Displace settings without another map bypasses the
  effect. OpenShop preserves the bypassed stage privately.
- `mapPath` loads a snapshot, not a persistent external reference.
  The batch runner can also snapshot its active document (index 0).
  The reference test uses the original file path for raster operations
  and PhotoCraft's open-document workflow for embedded Smart Filters.
  External PSD aliases/paths, other document indexes, native CMYK/Lab
  maps, high-depth maps and off-canvas samples are not verified or
  implemented. A map snapshot is capped at 16,777,216 pixels.
- `port/check_fx_distort.py` compares 156 RGB8 workflows including
  asymmetric maps with transparency, fractional shifts, masks,
  selections, overlapping curve points, replacement, re-render and
  mixed stacks. It checks the reference engine's decoded Smart Filter
  records and PSD/TIFF rendered results.
- Tilt-Shift, Iris Blur and Field Blur use a shared seven-level
  premultiplied Gaussian cascade. Only levels with nonzero weights are
  evaluated. Strips reuse one transposed plane rather than storing the
  pyramid. `--bench-inks` checks one 2,048-sample RGBA cascade against
  direct summation. This is a kernel measurement, not editor latency.
- Raster gallery controls follow selection bounds. Smart controls follow
  placed alpha bounds unless `pinSpace` is `canvas`. Iris uses the
  sharpest pin; Field uses a projected ramp for two pins and inverse
  squared distances for more. Smart Filter rows expose an Edit pins
  overlay for dragging centres or path points. Release commits the
  change; no live image preview during the drag. Radii and angles
  remain toolbar settings. OpenShop caps lists at 1,024 pins. Like Lens Blur,
  these settings round-trip privately in PSD and layered TIFF. The
  pinned writer warns and drops them.
- `port/check_fx_gallery.py` covers 155 RGB8 workflows. All 899
  premultiplied comparisons matched pinned PhotoCraft on macOS,
  including edit, replace, mask, selection, asymmetric transparent
  borders, object/canvas pin spaces, PSD and layered TIFF reopen.
  It compares retained changes with the live reference stack.
- Path Blur averages segment directions by distance and integrates
  tapered streaks across the dominant axis. It accepts up to 512 paths
  and 2,048 points in total. `--bench-inks` compares the axial fast
  path to the general sampler using a 50 px horizontal streak.
- Spin Blur gives the first overlapping ellipse priority. Arcs through
  32 px reuse midpoint rotation tables. Longer arcs interpolate adjacent
  half-pixel rings using cumulative sample sums. Row bands limit queued
  pixels. `port/check_fx_path.py` exercises both effects, including
  transparent edges, overlapping pins, near/full revolutions, crossed
  paths, taper extremes, empty paths, pin spaces, selection, masked
  and blended stacks. All 963 premultiplied comparisons across 168
  RGB8 workflows matched pinned PhotoCraft on macOS. This does not
  establish parity in high bit depth, CMYK or Lab.
- Lens Blur (`filter.blur.lensBlur`) uses nine aperture levels and
  interpolates in premultiplied RGBA. It supports six blade counts,
  rotation, curvature, focus, inverted depth, specular highlights and
  seeded uniform or Gaussian noise. Raster depth can come from alpha,
  the layer mask or a named/indexed channel. As in the pinned engine,
  Smart Objects reject channel depth and use full blur for layer-mask
  depth. They can vary blur by transparency. As with Shape Blur, the
  private PSD/TIFF settings only round-trip in OpenShop.
- `port/check_fx_lens.py` checks 125 RGB8 workflows, including actual
  layer masks and alpha channels, filter edits, selection, mixed stacks,
  opacity, seed extremes and strip boundaries. All 692 premultiplied
  comparisons matched pinned PhotoCraft on macOS. Named channel cases
  include both PSD and layered TIFF. The reference drops Lens Blur from PSD, so retained
  edits are compared against its live stack. This does not establish
  high-bit-depth or non-RGB parity. `--bench-inks` compares direct
  sampling with a rolling prefix table (under 4.5 MiB at 100 px).
- Shape Blur supports nine built-ins and portable `shapePath` contours
  (up to 16 KiB encoded, subject to vector complexity limits), not
  installed preset ID/name lookup. The radius is 5–1000 px. Each shape
  becomes weighted horizontal spans. The convolution uses a single
  premultiplied row prefix and bounded output bands. `--bench-inks`
  compares this with direct disk sampling.
- `port/check_fx_wide.py` exercises 211 workflows across these three
  filters. On macOS all 1,195 premultiplied RGBA comparisons matched the
  pinned engine. The comparison includes the reference's PSD warning:
  it omits Shape Blur from the standard list. OpenShop stores these stages
  and their positions separately in `openShopFiltersV1` on filterFXStyle.
  The reference reader displays the cache but drops the stage on re-render.
  OpenShop PSD and layered TIFF edits are checked against the still-live
  PhotoCraft stack; edits of PhotoCraft's own PSD against its reopened
  stack. This is not two-way editable Shape Blur exchange.
- Smart Blur (SmrB): radius and threshold 0.1–100, low/medium/high
  quality, normal/edgeOnly/overlayEdge mode. A strip cache reuses
  premultiplied pixels. Edge Only skips the smoothing pass. Packed RGB
  comparisons retain the normalized f32 threshold boundaries;
  `--bench-inks` checks Edge Only against scalar comparisons.
- Average preserves alpha, including on partially selected raster layers.
  Hidden RGB participates in the raster mean. On Smart Objects, placement
  clears hidden colors before sampling. Blur uses the RGB8 premultiplication
  and rounding rules for unlocked transparency. Blur More uses the fixed
  half-weight Custom kernel with transparent neighbors replaced by the
  center. No separate transparency-lock editing workflow is claimed.
- `port/check_fx_smart_blur.py` checks 165 workflows for these four filters.
  All 942 premultiplied RGBA comparisons matched the pinned reference on
  macOS. Cases include rectangular selections, the three edge modes,
  parameter merge/replacement, masks, blending, a 525-pixel strip crossing
  the cache boundary, live output, PSD exchange and Blood layered TIFF
  reopens with interpolation edits. Soft selection fallbacks are tested
  separately in Blood. Both engines rejected six invalid Smart Blur commands.
- Radial Blur: amount 1–100, spin or zoom, normalized center and draft,
  good or best sampling (64, 256 or 4096 intervals). Up to 128 paths are
  cached per render. Surface Blur: radius 1–100 px, threshold 2–255.
  Both repeat edge pixels. Surface Blur preserves alpha and ignores fully
  transparent samples. Large windows slide three 256-bin histograms.
  `--bench-inks` compares that path with direct weighting at radius 15.
  Like PhotoCraft, PSD writes integer radial amounts and surface thresholds;
  fractional values can change after a saved stack is re-rendered.
- `port/check_fx_blur.py` compares 96 workflows against the pinned engine,
  including 525×19 strips, masked stacks, parameter replacement, blend
  changes and fractional settings. All 552 premultiplied RGBA comparisons
  matched exactly on macOS (live, both PSD writers and Blood layered TIFF,
  including interpolation edits on reopened objects). Both engines rejected
  ten invalid commands. This does not cover all image sizes or depths.
- `port/check_fx_detail.py` checks 168 workflows for Motion Blur, High Pass,
  Sharpen, Sharpen More, Smart Sharpen and Unsharp Mask. It compares command replies and
  premultiplied RGBA for raster and embedded layers, including mask and
  blend cases, merged and replaced parameters, both PSD writers and
  re-rendering after an interpolation edit. Blood layered TIFF reopens
  are compared to the corresponding PSD results, not a PhotoCraft TIFF reader.
  Of 951 renders on macOS, 941 matched exactly; the rest differed by at
  most one channel level (horizontal Motion Blur at 63 and 2000 px).
  Integral horizontal distances of 32 px or more use sliding sums with
  half-weight endpoints for odd distances. Other angles and fractional
  distances use cached rows and combined bilinear samples.
- Smart Sharpen supports the non-legacy Gaussian variant (filterID 1131),
  radius 0.1–64 px, amount 1–500%, noise reduction 0–100%. Unsupported
  lens, motion and legacy descriptors are rejected, not silently converted.
  All 449 renders across 80 Smart Sharpen workflows matched the pinned
  reference exactly. Six invalid named commands were rejected by both.
  `--bench-inks` compares scalar and cached convolution on solid margins
  around a detailed strip. Constant windows reuse the first weighted sum,
  including its floating-point rounding. This is not a general speedup
  claim for photographs.
- `make test test-ui` exercises descriptors, selection coverage, history and mouse/keyboard events under dummy SDL. `python3 port/check_filters.py` inspects PSD metadata with psd-tools and checks PNG samples after PSD and layered TIFF edits, mask inversion, replacement and bypass. Batch TIFF save requires `tiff_layers: true`.
- `python3 port/check_fx.py` runs the pinned PhotoCraft PSD importer and exporter, not just the codec. It checks the 13 command IDs in order, Gaussian radius, Screen opacity, embedded bytes, selection mask and FEid planes. PhotoCraft hides the first filter and sets Multiply at 40%; OpenShop reopens that export, changes the radius and saves again. The final descriptor and source are checked independently.
- `port/check_fx_transfer.py` executes 122 transfers and 43 named edits on
  pinned PhotoCraft and OpenShop. It checks replies, stack order and parameters,
  mask coverage and enabled state, embedded sources, live pixels, both PSD
  writers in both readers, and rendering again from source. Of 825 premultiplied
  RGBA comparisons, 465 were exact; the rest differed by at most one level.
  The fixtures cover Invert, Solarize, Box Blur and Gaussian Blur (integer radii
  1, 2, 4, 5, 9 and 64), shared sources, two existing masks, bypass, hidden
  filters and fractional blend opacity. The SDL workflow copies one filter,
  moves the stack, undoes and redoes (`test-artifacts/filter-transfer.bmp`).
- Smart Box Blur and Gaussian Blur use premultiplied RGBA and repeat document
  edges. Gaussian uses an explicit kernel through radius 4, then three running
  box passes. Horizontal intermediates use strips of at most 8 MiB for supported
  dimensions. `--bench-inks` compares direct and running-sum line kernels.
  If a non-Normal stage changes coverage anywhere, it composites across the
  whole stage. The stack mask mixes premultiplied results.
- This is not the complete filter catalogue or a pixel match for every PhotoCraft kernel. RGB8 only; no linked filter masks, variable emboss height, Gaussian or monochrome noise. Unsupported filter descriptors can prevent editing; save to a new path. No Adobe application verification.

## Embedded Smart Objects

**FILE-215-1 and FILE-215-6, partial.** The reference is PhotoCraft's `crates/io/src/psd_export.rs` (`smart_blocks`), `crates/io/tests/it/smart_contents_identity.rs` and the pinned craft-psd Smart Object writer. The Blood implementation uses per-placement IDs, shared source IDs, PlLd and SoLd layer blocks, and embedded liFD records in a global lnk2 block. No external paths are resolved. The cached raster is distinct from the original file. The renderer inverse-maps the quad and interpolates alpha-weighted RGB. Integer translations use direct pixel copies. A drag decodes once and coalesces queued pointer positions.

- `make test test-ui`: native checks for shared versus independent copies, locked-instance rollback, stale clipboard content, clipped transforms, resize, transparency and history. The SDL dummy workflow places a nested type PSD, cancels and commits corner drags, replaces a copy, edits raster and layered contents in tabs, verifies undo and stale-save protection, then rasterizes. See `test-artifacts/smart.bmp`.
- `python3 port/check_craft_psd.py`: PhotoCraft's own library parses and validates both placement records, verifies byte-exact nested PSD extraction and two sources for three instances, re-encodes all three block types, then checks OpenShop's import and re-export.
- `python3 port/check_smart.py` (psd-tools 1.29.0, Pillow, NumPy): independently solves the destination-to-source homography and checks 1,093 interior samples, reads the source IDs and original PNG, rewrites the PSD, then verifies JPEG replacement through layered TIFF, rasterization and rejection of a damaged linked record.
- Limits: RGB8 supported sources, 128 MiB aggregate embedded bytes counting copies, convex quads. Editing contents converts to a layered PSD. No PSB, native .pcraft, external file watching or high-depth data. Unsupported descriptors and links can prevent opening. No Photoshop application or physical-device input test. Save to a new file.

### Per-instance interpolation

Move options and `layer.smartObjects.setInterpolation` support Nearest
(`nearest` or `nearestNeighbor`), Bilinear and Bicubic. Non-flat mesh warps
keep their own sampler. PSD caches the rendered pixels, not the override.
On reopen, replacement uses the default again in both applications.

`port/check_smart_interp.py` runs 132 workflows against 364af956: 11 placements
including shared, filtered, warped and perspective examples, four spellings,
and unchanged, Image Size or Canvas Size geometry. Each compares the live
render and replacement, then checks both writers' PSDs against the live
render and PhotoCraft's reopened cache and compares subsequent replacement.
Of 1,056 premultiplied RGBA comparisons, 1,038 were exact and the others
differed by at most one level. In 78 cases the reference replacement differed
after reopening. The SDL undo/redo capture is `test-artifacts/smart-interpolation.bmp`.

### Reset Transform

The Layer menu, Move options and `layer.smartObjects.resetTransform` reset
one embedded placement around its four-corner mean, using the source's
current dimensions. The warp is removed; sampler, filters and source identity
survive. Linked masks follow the relative projective transform. Unlinked
layer masks stay put. The SDL workflow exercises both controls, undo, redo
and no-op history (`test-artifacts/smart-reset.bmp`).

`port/check_smart_reset.py` compares 136 workflows with PhotoCraft 364af956.
It checks transform replies, both PSD writers' corners and embedded bytes,
linked and unlinked mask pixels, live renders, reopened caches and subsequent
replacement in both readers. Of 1,088 premultiplied RGBA comparisons, 992
were exact and the rest within one level. Reopening is not lossless in every
case: both programs change the same nearest-neighbour ties on the skewed,
filter-masked placement (peak 254). In 66 workflows PhotoCraft's replacement
after reopening differed from its live replacement. These tests do not
establish linked-file support, fractional vector source frames, off-canvas
filter mask storage or parity for arbitrary filter stacks.

### Non-destructive Smart Object Warp

- `port/check_smart_warp.py` checks 60 commands on translated, scaled and
  perspective placements against pinned PhotoCraft. The fixtures cover 15
  presets, Cylinder, one patch and uneven multi-patch grids. They compare
  `changed` and `rect` after checking the target in each editor. Each embedded
  PNG must remain byte-identical in both writers' PSDs.
- The 240 image comparisons allow one premultiplied RGBA level at 256x256:
  direct render, Blood PSD reopened in Blood, PhotoCraft PSD opened in
  Blood, and Blood PSD opened in PhotoCraft. All three reopen paths replace
  the 128x96 original with an 87x135 PNG and compare against PhotoCraft
  replacing its live source, so a preserved cache alone cannot pass.
- A placement keeps its own source-space warp. Mesh and Cylinder PSD
  transforms frame their control points. The writer emits PlLd and SoLd
  warp descriptors, with split meshes in SoLd quiltWarp. A stretched
  replacement subdivides a preset into 4x4 patches before scaling it.
  The SDL self-test splits a patch, edits, reopens, cancels, clears and
  undoes. Native tests cover shared instances, filters and layered TIFF.
- `port/bench_modify.py --smart-warp`: placement, Cylinder warp and PNG
  export of translucent 2048x1536 input on Apple Silicon. Binary knot
  search, preallocated buffers, interior bilinear taps and avoiding the
  first composite over empty space reduced the median from 737.1 to
  669.9 ms, identical PNG, five alternating trials per build after warmup.
- Limits: the desktop exposes stored source handles, not PhotoCraft's full
  grid fitting UI. No arbitrary split-point picker, anchor conversion or
  split removal. Projective fitting is bounded at 64 patches per axis;
  invalid or extreme projections can be rejected. Linked masks on
  re-edited projected meshes, alternate Replace Contents fits, unusual
  PSD units, Smart Filter ordering in other editors and off-canvas
  interchange remain unverified.

## Editable type

**Type Mask (RGB8).** `port/check_type_mask.py` sends 217 workflows to
PhotoCraft 364af956's engine-vector and OpenShop Blood. The 247 selection
replies matched, as did all 217 GRAY8 masks read back through PSD layer
masks. For whitespace cases only, a known corner marker transports an
empty selection through PSD. Tests cover all five explicit AA modes,
translucent and transparent colors, mixed runs, layer removal and retention,
vertical and boxed text, all 15 warps, four combination operations and
moving off-canvas masks back onto the document. The script default size
is 12 px, matching the pinned engine at 72 dpi.

The desktop test checks a clear-letter red overlay, additive commit,
undo/redo and cancellation of a vertical box. Native tests check the
linear-light tint, invalid parameters, and recovery after a 250,000 px
offset. The ink buffer is relative to the text, not the document origin.
Unlike PhotoCraft's sparse tile storage, this renderer limits the ink
rectangle to 32 Mi pixels and combined planes to 64 Mi pixels, so very
distant disjoint masks can be refused. Bitmap, Indexed and Multichannel
point type are covered below. Configurable Quick Mask color is not verified.

**Rotate Roman.** `port/check_type_rotate.py` compares 153 sequences with
PhotoCraft 364af956 across Inter Regular, Inter SemiBold and JetBrains Mono.
The 14,084 work path and shape knots matched exactly. On macOS 764/765
premultiplied RGBA comparisons were exact. The one difference was a single
level in the live upright render after disabling rotation (case 31).
Cases include mixed runs, punctuation, combined accents, scaling, optical
kerning, decorations, boxes, all 15 warps and edits after exchanging PSDs
both ways. The check also compares per-character BaselineDirection values
from both PSD writers. The SDL self-test turns a selection and checks undo;
native tests check hit testing, horizontal layout and layered TIFF.

Turned letters use proportional advances and the font's ascent and descent
to centre the baseline. Their outlines use the same placement for live
ink, warps and vector export. Upright-only text can still use cached glyph
masks. For 40 mixed vertical edits at 3840×2160 on macOS, `--bench-type`
measured 0.062 ms per dirty repaint versus 0.317 ms for a full repaint,
with identical pixels. This measures repaint, not layout or display.
Vertical alternate fonts, CJK composition and hyphenation remain unverified.

**Combining accents, partial.** `port/check_type_cluster.py` compares 198
edit sequences against PhotoCraft 364af956. All 12,568 work path and shape
knots matched; on macOS 989/990 premultiplied RGBA comparisons were exact,
one differed by one level. These include live edits, all 15 warps, stacked
marks, selected styling, kerning, and edits after PSD exchange both ways.
The test reads the original text from both PSD writers independently.
Native tests cover layered TIFF, hit testing and code-point splicing;
the desktop self-test checks navigation, deletion and undo.

For same-style U+0300–036F marks the renderer tries canonical composition,
then contextual glyph substitution and mark-to-base or mark-to-mark anchors.
If needed it can retry a pair with bundled DejaVu Sans Regular or Bold.
Only the displayed glyphs change. This is not full Unicode normalization,
grapheme segmentation, general font fallback or complex-script shaping.

**All caps and synthetic small caps.** `port/check_type_caps.py` compares
189 edit sequences against PhotoCraft 364af956. All 14,199 vector knots
matched. On macOS 940/945 premultiplied RGBA comparisons were exact; five
differed by at most one level. The check reads both PSDs to compare the
original text and every UTF-16 FontCaps entry, including the trailing
return. Cases cover Cyrillic, Greek, accented Latin, multi-glyph uppercase
expansions, mixed styles, decorations, optical kerning, upright columns,
paragraphs and all 15 warp presets. Native tests cover layered TIFF and
caret mapping across expansions.

Like PhotoCraft, uppercase substitution requires unchanged UTF-8 byte
length. Ink glyphs may outnumber source characters without adding caret
stops. None of the three bundled faces provides OpenType `smcp`; lowercase
letters use synthetic 70% capitals. This does not verify true small caps,
arbitrary fonts or general complex shaping.

**Pair kerning, partial.** `port/check_type_kerning.py` compares 162 edit
sequences with PhotoCraft 364af956 across the three bundled faces. All
9,543 vector knots matched. On macOS 795/810 premultiplied RGBA comparisons
were exact and the other 15 differed by at most one level. Cases include
Metrics, Off, manual values and relative caret edits, optical spacing,
changed size, color, tracking, scale, script and face, insertion, decorations,
upright vertical type, all 15 warps and edits after PSD exchange both ways.
Native tests also cover separate optical text objects in PSD and layered TIFF.
The reader uses numbered Txt2 objects matched by TextIndex and text, not
the older named schema. Optical mode uses a minimal numbered model; unrelated
Txt2 features are not preserved. Manual values round to whole thousandths
of an em in EngineData. Photoshop itself has not been tested.

During live edits the renderer keeps up to 262 unscaled ink profiles across
size and tracking changes. A macOS `--bench-type` run averaged 0.109 ms to
rebuild the optical layout versus 0.003 ms with reuse over 40 edits. The
benchmark compares rendered pixels at every step but times only layout.

**Faux bold, bundled faces.** `port/check_type_bold.py` exercises 105
sequences against PhotoCraft 364af956, covering small and large sizes,
partial spans, accents, Cyrillic, faux italic, scaled and shifted glyphs,
decorations, vertical text, paragraph boxes, insertion and all 15 warps.
On macOS all 525 premultiplied RGBA comparisons and 8,771 path knots
matched, including edits after PSD exchange. Live type thickens the
contours before shear and scale. Work paths and shapes use the original
outlines with the adjusted advances. This does not test font matching
or synthetic weight requested by a missing font.

The vector renderer retains at most 128 unplaced outlines of up to 256
segments each. Seven alternating macOS runs of `--bench-type` measured
median dirty faux-bold redraws of 0.080 ms without this cache and 0.064 ms
with it (40 warm edits per run, 3840×2160 canvas, short text). Each run
checked full versus dirty pixels. These timings exclude layout and display.

**Baseline and scaling, partial.** `port/check_type_baseline.py` compares
96 edit sequences with PhotoCraft 364af956 across the three bundled
faces. All 8,532 work path and shape knots matched. On macOS 477/480
premultiplied RGBA comparisons were exact; three differed by at most
one level. Cases include superscript, subscript, relative and absolute
shifts, separate width and height percentages, insertion, overlapping
styles, decorations, vertical text, paragraph text and all 15 warp
presets. The checks include edits after exchanging PSDs in both
directions. Native tests also cover layered TIFF, resizing and clicking
raised text. This does not verify complex shaping or arbitrary fonts.

**Mixed text colors, partial.** `port/check_type_color.py` compares 99
workflows with PhotoCraft 364af956. All 9,333 path knots matched. On
macOS, 487/495 premultiplied RGBA comparisons were exact and eight
differed by at most one level. Coverage includes transparency, negative
tracking with overlapping letters, repeated colors, underlined spaces,
vertical and warped type, edits after PSD exchange in both directions
and single-fill shape conversion. Native tests cover a layered TIFF,
Unicode insertions and partially filled tiles. The SDL test clicks a
swatch and applies it to one selected word, then undoes the edit
(`test-artifacts/type-color.bmp`).

Each distinct RGBA8 color gets one coverage pass in first-use order.
Mixed passes accumulate in premultiplied f32 on touched 32x32 tiles;
single-color text skips that allocation. Forty warm three-color
Warp Text repaints at 3840x2160 averaged 0.307 ms using the previous
paint bounds versus 0.816 ms clearing the full plane in one Mac run,
with identical pixels. This excludes layout, display and compositing
other layers. No HDR, CMYK, font color glyphs or wide-gamut guarantee.

**Mixed sizes, tracking and leading, partial.**
`port/check_type_metrics.py` compares 105 edit sequences with PhotoCraft
364af956. All 10,197 knots matched in work paths and shape masks.
On macOS, 523/525 premultiplied RGBA comparisons were exact; two
differed by one level. These compare live type, shape pixels and AA edits
before and after PSD exchange in both directions. Cases include relative
spacing changes, automatic leading, overlapping runs, text replacement,
box and vertical text and all 15 warp presets. Tracking changes break
pair kerning. Upright text centers each glyph on its tracked advance.

The SDL test changes size, tracking and leading on one selected word
and checks undo (`test-artifacts/type-metrics.bmp`). Native tests cover
scaling, snapshots, PSD and layered TIFF. Scope: 1–512 px, integer
tracking from -1000 to 10000, absolute 0.01–5000 px leading or automatic
at the default 120%. Custom paragraph auto-leading percentages and
nonpositive character advances are not reproduced.

**Mixed fonts, faux italic, underline and strikethrough, partial.**
`port/check_type_marks.py` applies the same edits to the same PSDs in
Blood and PhotoCraft 364af956. Across 126 cases, all 14,089 knots matched
in work paths and converted shapes. On macOS, 607/630 premultiplied RGBA
comparisons were exact; the others differed by at most one channel level.
Checks include live text, changing AA after PSD exchange in both
directions, and shape pixels. Cases cover overlapping character styles,
Unicode edits, vertical and paragraph text, multiline text, overflow
and all 15 warp presets. The first box baseline uses the tallest first-line
ascender and the warp frame uses the maximum reach on each side.

The SDL test changes a selected word's face, italic and decorations and
undoes the changes (`test-artifacts/type-faces.bmp`, `type-marks.bmp`).
Native tests cover UTF-16 surrogate pairs in TySh and a layered TIFF
round trip. Up to 4,096 runs per layer.
Only the bundled faces and synthetic italic and bold are supported. This does
not verify arbitrary Photoshop style sheets or rich clipboard transfer.

`--bench-type` includes 40 decorated 4K repaints checked against full
clears and 40 tracking edits on a three-face line. The latter times
layout only, not drawing or display, and verifies rendered pixels
after timing. A macOS run averaged 0.587 ms reloading two secondary
fonts versus 0.001 ms reusing them. Reuse is local to the editing session.

**Create Work Path and Convert to Shape, partial.**
`port/check_type_path.py` compares 66 pairs of conversions against
PhotoCraft 364af956 across the three bundled fonts. Cases include counters,
accented and Cyrillic letters, italic, columns, paragraph overflow,
multi-line type and all 15 warp presets. All 7,343 knots matched in both
the PSD work path and the shape vector mask, including controls and
subpath operations. On macOS 218/264 premultiplied RGBA comparisons
were exact, the rest within one level. These include live conversion,
recoloring and moving the shape, and edits after exchanging PSDs.

- Work Path reads even locked type and clears the pixel selection.
  Conversion to shape keeps the layer ID, name, opacity, pixel selection
  and work path. SDL checks both undo/redo cycles; see
  `test-artifacts/type-path.bmp`. Native tests include layered TIFF.
  Scripts also accept `type.rasterizeTypeLayer`.
- Above 16 components, the rasterizer maintains a tree of Boolean path
  operations instead of folding the full contour list at each crossing.
  On Apple Silicon the three-line 2048x1536 benchmark including PNG
  export measured 184.4 ms vs 205.5 ms before this optimization (median
  of five alternating runs after warmup, identical output). A twelve-line
  sample previously exceeded the work guard and now renders.
- One active or named type layer per conversion. Color, face, size, spacing,
  faux italic and decorations can vary by span. Empty shapes and conversion over a separate vector
  mask are refused. The shared path limits include 4,096 contours, 100,000
  knots, 100,000 flattened segments and scanline work limits.

**Type anti-aliasing and orientation, partial.** `port/check_type_aa.py`
compares 105 anti-aliasing and six orientation replies against PhotoCraft
364af956. Each bundled face is tested in all seven modes on horizontal,
warped, italic, vertical and boxed text at 42 px. The box puts descenders
below its bottom edge and hides an overflowing second line. On macOS,
172 of 222 premultiplied RGBA renders matched exactly and all others
differed by at most one channel level. All 222 PSD exchange edits matched
the receiving engine's native result. The checker also reads the AntA enum
and EngineData number separately with psd-tools. The Windows modes are
distinct PSD values, not OS-specific subpixel rendering.

The SDL test changes the mode, undoes it without losing the selection,
applies Crisp and verifies it after PSD reopen and further editing.
See `test-artifacts/type-crisp.bmp`. Flat type caches masks by both
fractional coordinates. None thresholds the combined outline coverage.
This does not verify arbitrary sizes, rotating Roman glyphs, other
scripts, Arial-specific edge calibration or full paragraph composition.

**Warp Text, partial.** `port/check_type_warp.py` drives PhotoCraft
364af956 and Blood on the same editable point type. It checks 51 replies,
including all 15 presets on each bundled face, both axes, distortion,
clamping, clear, zero bend and a transform with movement. On macOS 102/102
premultiplied RGBA renders before and after changing the text matched
exactly. All 102 cross-reader
checks matched exactly: after exchanging PSDs, editing to BOOK in the
receiving engine produced that engine's own result. These are distinct
from cross-engine pixel comparisons.

- SDL exercises preview, commit, cancel, undo, redo and editing the bent
  line. Blood tests cover mixed layer targets, locks, kerning, pointer
  inversion, clipped repaint and layered TIFF. The preview reuses the
  font and working plane. On Apple Silicon, 40 warm 4K Arc repaints
  averaged 0.111 ms versus 0.408 ms clearing the entire plane, with
  identical pixels. This excludes layout, compositing and display.
- Warp style applies to the whole layer. No nonidentity custom
  meshes or cylinders. The reference comparisons do not establish pixel
  parity for paragraph or vertical layout, faux italic, missing glyphs
  or other sizes. Folded text can have ambiguous pointer positions.
  Warp geometry is capped at 1,048,576 edges.

**TYPE-218-8, partial.** The pinned reference is PhotoCraft's `docs/scorecard.md` and `crates/ui-egui/src/tools/type_tool/canvas_tests.rs`. Blood tests exercise word, wrapped line, vertical column, hard-break paragraph and select-all ranges and the sixth-click reset. The SDL dummy workflow creates box text, replaces a selection, cuts and pastes through SDL, tests both undo scopes, saves a PSD, reopens it, cancels an edit and edits it again. See `test-artifacts/type.bmp`. It injects click counts; device timing, IME composition and OS clipboard behavior still require native testing.

- `python3 port/check_craft_psd.py` checks point and box TySh records with PhotoCraft's pinned reader, including Unicode, transform, face, fill, size, tracking, italic and justification.
- `python3 port/check_type.py` uses psd-tools 1.29.0 to inspect vertical and horizontal type, rewrite a PSD, then check edits and rasterization against layer and composite pixels. Blood tests also cover embedded type in layered TIFF.
- `python3 port/embed_fonts.py` regenerates three embedded OFL faces from the pinned PhotoCraft commit. The native outline parser is for those trusted bytes only. The editor caches glyph masks (16 MiB alpha budget) and clears only the previous painted bounds during a session. `./openshopblood --bench-type` compares 40 warm 4K repaints with full-plane clearing and checks every pixel. This excludes shaping/layout, compositing and display.
- Scope: RGBA8 colors, 16 KiB UTF-8, 1–512 px, code-point navigation except for joined accents, simple whitespace wrapping, pair kerning for bundled Inter faces, limited accent fallback, no general complex shaping, bidi or path text. Not a pixel match to PhotoCraft. PSD import targets translation-only TySh with the bundled fonts; unsupported transforms and fonts can prevent opening. Additional descriptor properties and paragraph styling may be lost. Always use a new output file.

## Bitmap and Indexed Color PSDs

`port/check_palette.py` tests 131 single-plane PSD workflows against
PhotoCraft 364af956. The 77 unedited cases check the original index or bit
plane, including duplicate palette entries, transparency, MSB-first rows
and widths 1, 7, 8, 9, 127, 128 and 173. Both modes read raw, PackBits and
ZIP; Indexed also reads ZIP prediction. Output is raw. All 131 live and
reopened premultiplied RGBA images matched in both directions. PhotoCraft
checked mode and palette after opening the Blood output. The 54 point-type
commits also matched the selection bytes and command replies. These use
the upstream Type tool's working-layer flag, not an ordinary type.create.
The local `type.commit` gesture invokes the same code as the desktop.

The SDL test opens each mode, paints through a selection, checks undo/redo,
saves, reopens and converts to RGB with undo/redo. The index lookup uses
a 4,096-entry exact-key cache. On macOS `--bench-palette` took 1.414 ms
versus 30.459 ms for uncached mapping with identical indices on a repeated
512×256 test pattern with 256 colors. This measures mapping, not PSD I/O.

No PSB, layered Indexed or Bitmap output, extra channels, palette editor,
managed profiles, general mode conversion or dithering is implied.
Layered saves require conversion to RGB or flattening.

## Multichannel PSDs

`port/check_inks.py` compares 141 workflows with PhotoCraft 364af956.
Inputs cover one through six channels, RGB conversion to three
process inks, Unicode channel names, unlabelled planes, mixed alpha and
spot data, and raw, PackBits, ZIP and ZIP prediction. The first 65 text cases
exercise all inks or a named/indexed target, point-type commits and
clipped glyph printing with new, add, subtract and intersect selections.
PhotoCraft reopens the Blood PSD and checks channel count, names, spot
classification and every 8-bit sample. Samples and selection replies
matched exactly. Live and exchanged previews differed from PhotoCraft
by at most one RGB level out of 255. The desktop test also checks targeting,
undo/redo, preview export, conversion in both directions and PSD reopen.

The 56 reverse-conversion workflows include printing before conversion,
interleaved alpha channels and repeated RGB/Multichannel cycles. Of these,
48 finish in RGB (23 by channel inversion, 25 by rendering only the inks);
all 48 matched RGB bytes exactly, including PSD exchange both ways. Eight
finish with new separations. In 18 additional exchanges PhotoCraft sets
the RGB layer to 50% opacity. The Blood export preserves the negative
layer count, channel names and alpha samples; the preview alpha is 128,
independent of the named channels. RGB PSD supports up to 16 extras
besides merged transparency and 256 Mi total merged samples. Display
records are RGB only. No spot proofing claim.

Scope: flat 8-bit PSD, up to 16 channels, 16,384 pixels per dimension,
64 Mi pixels and 128 Mi channel samples. Output is raw. Spot planes invert
PSD samples; alpha planes do not. The display uses RGB ink colors, solidity
and default 20% dot gain, not press color management. The preview uses
a 256-entry gain table and 4,096-pixel strips. Run `--bench-inks` to
compare it with direct per-sample exponentiation on a synthetic CMY image.
No editable Multichannel layers, custom dot gain,
non-RGB display spaces, 16/32-bit documents or PSB support is claimed.

### RGB8 fills over transparency

`port/check_rgb_fill.py` compares 274 solid fills with pinned engine-paint:
33 blend modes plus Behind and Clear. Fixtures cover opaque, translucent
and new empty rasters, fractional opacity, source alpha, Preserve
Transparency and antialiased ellipse selections. Merged PSD samples match
exactly in both directions. Layer checks compare alpha and visible RGB,
including hidden RGB for Preserve Transparency. Runtime layer IDs are
session-local. The desktop test opens the Shift+F5 dialog, selects Clear,
changes opacity, cancels, reopens, applies by mouse and undoes the edit.
The RGB dialog does not implement pattern, history or content-aware fills.

### Pencil

`port/check_pencil.py` compares 554 RGB8 workflows with pinned engine-paint:
odd/even grid placement, turns, spacing, selection edges, transparency,
Auto Erase, RGB modes, pressure, sampled tips, angles and measured rim
bands up to 500 px. It checks replies, merged PSD samples, layer alpha
and visible colors through both readers. `port/check_native_pencil.py`
adds 240 RGB8, Gray8, Lab8 and CMYK8 cases with component targets, opacity,
pressure, Auto Erase and Eraser. Flat Gray PSD backgrounds retain their
opacity. The SDL test exercises size, cancel, foreground/background strokes,
undo and redo. The replay benchmark compares 48 pointer updates against
full redraw. These tests do not establish indexed color,
deep color, hardware stylus or arbitrary brush preset parity.

### Healing Brush

The RGB8 Healing Brush uses the Clone Stamp's frozen source and slot
geometry. It defaults to unaligned sampling. Normal and blend modes
solve the texture correction over the brush footprint before applying
selection and opacity. Replace bypasses the solve. Pattern sources use
the first point, alignment or explicit phase without changing slots.

- `port/check_healing.py` compares 559 workflows and 583 PSD documents
  with pinned PhotoCraft: replies, offsets, damage, merged samples,
  layer bounds and planes in both directions. Cases include free canvas
  edges, missing source pixels, all factory brushes, seven built-in
  patterns, cross-tab strokes and dabs up to 600 px.
- After `make test-ui`, `port/check_healing_ui.py` compares five SDL
  results (Normal, Replace, Multiply, Bricks and cross-tab) and the
  sampled drag preview. The self-test checks cancellation, source
  pairing, undo and redo. The preview comparison uses the corresponding
  PhotoCraft Clone Stamp texture, not a capture of its GUI.
- The solver restricts the boundary mismatch to coarser grids, then
  interpolates and relaxes three successive sweeps one row apart.
  `--bench-inks` compares the staggered updates to a serial float
  reference. Regenerate scalar kernels with
  `rust2blood module port/heal_math.rs openshopblood.heal_math`.

Not verified: mask/channel targets, other color models and depths,
wrapping, adjustment-layer sampling, cross-profile conversion or
external pattern libraries. Solved strokes are capped at 8,388,608
covered samples and a 16,777,216-pixel solve rectangle. The legacy HL
tool is separate; these comparisons exercise J.

### Clone Stamp

The native RGB8 tool freezes destination tiles before the first write.
A drag that crosses its own path samples the original pixels. Transformed
sources use pixel-center mapping and premultiplied bilinear sampling.
The five session slots preserve a sampled layer, alignment and transform.
The batch commands are `paint.cloneStamp` and `cloneSource.{list,select,set,resetTransform,overlay}`.

- `port/check_clone_stamp.py` checks 347 workflows and 371 documents
  against pinned PhotoCraft, including all factory tips, pressure,
  selection, negative bounds, partial alpha, Behind and other blends,
  layer sampling, cross-document sampling and slot edits. It compares
  replies, merged samples, signed layer bounds and each layer plane in
  both PSD directions. Generated document and layer identifiers are
  compared by identity relationships rather than numeric allocation.
- After `make test-ui`, `port/check_clone_stamp_ui.py` compares four SDL
  results: an overlapping drag, aligned second stroke, flipped/rotated
  unaligned stroke and a stroke into a second tab. The SDL self-test
  also checks cancellation, slot switching, preview, undo and redo.
- `--bench-inks` checks 48 incremental updates against full replay for
  translated and rotated cloning. Regenerate the arithmetic with
  `rust2blood module port/clone_math.rs openshopblood.clone_math`.

Not established: periodic wrap, mask/channel or non-RGB targets, profile
conversion between documents, complex composites outside the canvas,
or a full source-image overlay. The desktop draws a source crosshair;
the overlay command stores options only. Splitting or merging documents
resets the batch slots.

### Session brushes and factory presets

`tools.setBrush`, `brush.get` and `brush.presets.*` share settings for
one batch. The library supports listing, saving, updating, selecting,
renaming, moving and deleting presets and organizing folders. Stroke
overrides are temporary. The SDL picker switches between built-in and
imported brushes without discarding the imported library.

- `port/check_presets.py` compares 474 workflows with pinned PhotoCraft:
  brush and library replies, brush locks, pressure, sampled tips, color
  capture, timed Dodge/Burn holds and drags, damage and bidirectional
  PSD exchange on RGB8 fixtures.
- After `make test-ui`, `port/check_presets_ui.py` compares the merged
  preview and layer samples from a desktop stroke with each of the 39
  factory brushes. This covers one stroke per brush, not every setting
  combination, tablet hardware or persistence across launches.

Regenerate the embedded definitions with `python3 port/embed_brushes.py`
and the dual-tip scaling kernel with
`rust2blood module port/preset_math.rs openshopblood.preset_math`.

### Smudge

The SM tool and `paint.smudge` carry a square of premultiplied samples
through a stroke. Pressure can change the deposit diameter without
changing the pickup area. The renderer saves the carried samples with
recent tile edits so a change to the smoothed path can rewind both.
For non-normal RGB8 modes, the blend uses the pre-stroke backdrop.
Other verified color formats use Normal, as in PhotoCraft.

- `port/check_smudge.py` compares 551 color workflows and 436 target
  workflows against the pinned engine, including damage replies, merged
  samples, layer or mask records and PSD exchange in both directions.
  Cases include Finger Painting, color changes, all seven modes, pressure
  points, turns, Sample All Layers, signed bounds, Quick Mask and extra
  channels. RGB8, Gray8, Lab8 and CMYK8 are covered.
- `make test-ui` exercises the toolbar, the 100% Alt override, cancel,
  undo and redo. Then `port/check_smudge_ui.py` compares two SDL
  pressure drags with corresponding PhotoCraft commits, one using
  distance spacing and one using timestamped speed spacing.
- `--bench-inks` compares 48 incremental previews with full replay.
  Regenerate the scalar kernels with
  `rust2blood module port/smudge_math.rs openshopblood.smudge_math`.

The batch swatches support hex and normalized RGB(A) foreground and
background, swap and default colors. This does not establish parity for
picker model metadata, exact HDR values, all tool consumers or arbitrary
brush presets. The timed comparison uses OpenShop's desktop controls;
the session brush tests cover batch settings separately.
Clipped and smart-layer sampling, higher depths and hardware tablet
drivers remain unverified.

### Blur and Sharpen

The BL and SH tools and `paint.blur` / `paint.sharpen` snapshot neighboring
samples before each dab. Blur and standard Sharpen use a 3 x 3 window.
Protect Detail uses a separable Gaussian with a bounded high-pass
correction. Travel determines how much sharpening a step applies;
stamps at the same center add only fresh coverage. Sample All Layers
keeps a separate floating-point composite. Both that composite and
the active layer rewind when smoothing changes recent dabs.

- `port/check_focus.py`: 543 RGB8, Gray8, Lab8 and CMYK8 workflows
  covering Normal, Darken, Lighten, Hue, Saturation, Color and Luminosity,
  transparency, selection, strength, partial channels and repeated edits.
- `port/check_focus_targets.py`: 654 workflows covering layer masks,
  extra and spot channels, Quick Mask and signed layer bounds.

The comparisons check damage, merged and target samples and PSD exchange
in both directions. The SDL self-test exercises settings, preview,
commit, cancel, undo and redo. The ink benchmark compares 48 updates
with full replay for each filter. Sample All Layers is limited to
supported raster stacks; clipped groups, smart layers, higher depths,
custom profiles and timed airbrush buildup remain unverified.
Regenerate the scalar kernels with
`rust2blood module port/focus_math.rs openshopblood.focus_math`.

### Dodge and Burn

The DG and BN toolbar tools and `paint.dodge` / `paint.burn` use the
original sample to calculate both the requested exposure and the
full-exposure limit. The renderer accumulates strength separately for
each channel. Repeated deposits at one center share coverage. Smoothing
can rewind recent dabs, including their tone state, before rendering
the revised path. A flat CMYK8 layer gains an independent alpha plane
when a tone edit actually changes off-canvas inks.

- `port/check_dodge_burn.py`: 878 workflows across RGB8, Gray8, Lab8
  and CMYK8. These include all three ranges, protected and unprotected
  tones, alternate-tool curves, selection, partial color targets,
  transparency, spacing, flow, smoothing and exposure limits.
- `port/check_tone_targets.py`: 636 workflows checking layer masks,
  alpha and spot channels, Quick Mask and signed layer bounds.

The scripts compare damage replies, merged samples, native layer or
mask data and PSD exchange in both directions. The SDL self-test checks
tool selection and settings, Alt-swap, click and drag previews,
cancellation, undo and redo. The ink benchmark checks 48 preview
updates per tool against full replay. Timed airbrush buildup is covered
on RGB8 only. Higher depths, filter masks and non-default CMYK profiles
remain unverified.
Regenerate the scalar kernels with
`rust2blood module port/tone_math.rs openshopblood.tone_math`.

### Sponge

The SP toolbar tool and `paint.sponge` apply dabs in order, retaining
floating-point layer samples until the stroke is mixed back through
selection and opacity. RGB Vibrance uses the measured shadow and
highlight response at the requested spacing. Gray8 and Lab8 have
special 50% Flow responses. A script without Flow uses 100%; the
desktop control starts at 50%. The native Gray8 PSD reader now retains
signed layer rectangles, including transparent samples outside the
canvas that can change without affecting the merged image.

- `port/check_sponge.py`: 496 workflows covering RGB8, Gray8, Lab8
  and CMYK8, color targets, both modes, Vibrance, repeated strokes,
  selection, opacity and spacing.
- `port/check_sponge_targets.py`: 352 workflows covering mask samples,
  Quick Mask, extra channels and signed layer rectangles in all four
  color models. The comparisons include command replies, merged samples,
  native layer or mask records, and PSD exchange in both directions.

The SDL self-test selects the tool and changes its settings, checks a
single click and drag, then exercises cancel, commit, undo and redo.
The ink benchmark compares 48 incremental updates with full replay.
When smoothing moves earlier deposits, the preview can rewind up to
32 dabs (8 MiB of samples), otherwise it replays from the original.
Regenerate the scalar kernels with
`rust2blood module port/sponge_math.rs openshopblood.sponge_math`.
Higher depths, filter masks and arbitrary profiles are not verified.

### Color Replacement

The desktop tool (Alt+Shift+B) and `paint.colorReplacement` sample
the original layer while accumulating changes to the working colors.
They keep alpha, blend at native channel precision and apply selection
and opacity at the end. Find Edges subtracts the local slope before
penalizing a color step. With anti-aliasing off, a dab must change a
stored channel before its edge is hardened. The last spacing step is
held until the stroke travels past it.

- `port/check_color_replacement.py`: 584 RGB8 workflows including
  defaults, all four modes, sampling, limits, tolerance pressure,
  selection boundaries, transparency and opacity.
- `port/check_native_replacement.py`: 192 Lab8 and CMYK8 workflows
  including selected drags and native channel comparisons.
- `port/check_replacement_brush.py`: 543 workflows including signed
  RGB and CMYK extents, endpoint spacing, sampled tips, Wet Edges,
  pressure, noise, hard edges and flow.

The checks compare replies, merged samples and PSD layer records in
both directions. The SDL test checks option changes, live preview,
cancel, commit, undo and redo. The ink benchmark compares 48 preview
updates to full replay. These checks do not cover higher depths,
arbitrary ICC profiles, every brush preset or CMYK picker state.
Regenerate the edge kernels with
`rust2blood module port/recolor_math.rs openshopblood.recolor_math`.

### Background Eraser

The desktop and script paths share the same sequential tiled renderer.
Sampling and connectivity use the original pixels; subsequent dabs
compare against the partially erased and decontaminated working colors.
Contiguous uses a strongest-path flood and Find Edges tests neighboring
color steps. The preview reuses unchanged deposits when the previous
stroke remains an exact prefix. The ink benchmark checks its output
against full replay over 48 updates.

- `port/check_background_eraser.py`: 432 RGB8 workflows across all three
  sampling modes and limits, protection, pen tolerance, Shift clicks,
  partial selections and translucent layers.
- `port/check_background_brush.py`: 144 RGB8 sampled, aliased, wet,
  pressure, spacing, noise, ellipse and flow cases.
- `port/check_native_background.py`: 171 Gray8, Lab8 and CMYK8 workflows,
  including individual and paired color channels in Lab and CMYK.
- `port/check_background_extent.py`: 240 signed RGB and CMYK layer
  workflows, including off-canvas strokes and sub-half-pixel pressure.

The comparisons check command replies, PSD merged samples and native
layer records including hidden colors in both directions. They do not
establish parity at higher depths or for all brush presets. The SDL test
checks mode selection, options, drag preview, cancellation, undo and redo.
Regenerate the weighting and color cleanup kernels with
`rust2blood module port/background_math.rs openshopblood.background_math`.

### Magic Eraser (RGB8, Gray8, Lab8 and CMYK8)

`port/check_magic_eraser.py` compares 352 workflows including background
promotion, alpha, selected components, contiguous and global matching,
opacity and composite sampling. `port/check_magic_extent.py` adds 432
signed layer workflows with repeated clicks and selection boundaries.
Both compare replies and PSD layer records including hidden samples,
empty bounds and round trips through both readers. `port/check_gray_magic.py`
adds 140 Gray8 workflows with repeated clicks and fully erased layers.
`port/check_native_magic.py` checks 180 Lab8 and CMYK8 workflows,
including individual and multiple channels. `port/check_lab_magic.py`
checks 160 single-raster workflows including out-of-gamut colors and
independent alpha. `port/check_press_magic.py` adds 432 CMYK8 workflows
including displaced layers, mixed opacity and All Layers sampling.
The desktop self-test checks Alt+E, opacity, undo and redo in RGB, Lab
and CMYK. Higher depths, layered Lab and arbitrary compositing stacks
are not established by these tests.

The active-layer full-canvas RGB, Gray and Lab paths read the layer
directly and track bounds during the flood without copying the image.
Only hard matches seed
the one-pixel fringe. Lab uses the stored channels, not its display
preview. Active-layer CMYK compares RGB triples derived directly from
the four process inks. Regenerate that conversion and the opaque RGB
weighting function with
`rust2blood module port/magic_math.rs openshopblood.magic_math`.

### Block Eraser

The native Block tool rounds each edge separately, includes the final
pointer position and unions stamps as 64-bit tile rows before applying the
selection. `port/check_block.py` checks 160 RGB8 workflows with zoom ratios
from 0.125 to 256, including the measured one-third and two-thirds cases,
short drags, subpixel misses and ignored brush settings. The higher zoom
ratios are script tests, not claims about the desktop zoom range.
`port/check_native_block.py` adds 210 RGB, gray, Lab and CMYK composite and
component workflows. `port/check_block_masks.py` checks 150 layer mask,
Quick Mask, alpha, spot and multichannel workflows. `port/check_block_extent.py`
checks 360 displaced RGB and CMYK workflows including hidden color and
alpha in both PSD readers. The SDL test checks the number of erased
pixels at 100% and 200%, cancellation, undo, redo and revealing a layer
mask without altering its raster. No Erase to History or Background
Eraser equivalence is implied.

### RGB8 round Brush and Eraser

`port/check_rgb_brush.py` compares 215 seeded workflows against pinned
engine-paint, including 33 brush blend modes, Behind, Clear, Eraser,
partial source alpha, antialiased selections, pressure-free curves,
new empty layers and opaque backgrounds. Checks include command replies
and damage bounds, exact merged PSD samples, layer alpha and visible RGB.
PhotoCraft recomposes the exported layers on reopen. Opaque flattened
RGB PSDs open with position and transparency locked, so Eraser uses the
background swatch rather than cutting holes. Four fixtures exercise raw,
PackBits, ZIP and ZIP prediction input. This does not cover
textured tips, jitter or the legacy Square and Diamond tools.

`port/check_rgb_pressure.py` adds 138 seeded RGB8 comparisons with
pressure-controlled diameter, spacing and coverage, mixed array/object
samples, top-level overrides, selection, smoothing and tiny hard Eraser
dabs. It checks the same damage replies, merged PSD bytes, layer alpha
and visible RGB, including PhotoCraft's independent recompose. Alt/Option+P
selects pressure controls for SDL touch input. The UI self-test injects
synthetic SDL touch events, including a second contact, undo and focus loss.
Those pressure checks do not verify physical tablet input or timed samples.

`port/check_rgb_texture.py` compares 167 round RGB8 workflows using the
same reply, damage, PSD and layer checks. Cases cover five procedural
textures, float and little-endian base64 gray tiles, ten mask modes,
scaled wrapping, level adjustments, inversion, per-dab vs accumulated
coverage, noise, linear pressure and fade depth controls, seeded depth
jitter and light Eraser strokes. Alt/Option+N cycles procedural patterns
on desktop. The editor prepares the pattern once per drag and shares
per-tip samples across dabs in each tile. Stored pattern references and
sampled brush tips are outside these checks.

`port/check_rgb_dynamics.py` adds 234 round RGB8 Brush and Eraser
workflows. It checks command damage, merged PSD samples, layer alpha and
visible RGB on import and independent recompose. Coverage includes size
before and after jitter, pressure and fade spacing, separate Transfer flow
and opacity, toolbar overrides, tiny Eraser dabs and monotone curves for
size, flow, opacity and texture depth. Alt/Option+J selects four desktop
presets; the SDL test injects a light touch with Pressure Flow alone.
These tests do not establish tilt, rotation, non-round shape dynamics,
Mixer Brush or physical tablet parity.

`port/check_rgb_scatter.py` compares 230 seeded round RGB8 Brush and
Eraser workflows. It checks perpendicular and both-axis scattering,
single clicks and curved strokes, count limits, pressure and fade,
per-dab size, Transfer and texture jitter, selections and new layers.
Checks include damage, PSD samples, layer alpha and visible RGB in both
directions. The Alt/Option+S desktop panel uses an isolated sample stroke.
The SDL test checks preview changes, cancellation, mouse adjustment,
application, paint and erase, and saves `test-artifacts/editor-ui-scatter.bmp`.

`port/check_rgb_color_dynamics.py` compares 265 seeded RGB8 workflows
including foreground/background control, HSV variation, purity, per-tip
and per-stroke color, alpha, blend modes, overlapping dabs at the opacity
ceiling, scattering, texture and Transfer. Checks include replies,
merged PSD samples, layer alpha and visible RGB after independent
recomposition. `port/check_native_color_dynamics.py` adds 80 workflows
on Gray8, RGB8, Lab8 and CMYK8 data, including component targets and
native Lab and CMYK layer samples. Dabs convert before accumulation;
the active tile holds floating-point color weighted by raw coverage.
Alt/Option+C opens a Round Brush panel. The SDL test exercises its RGB
preview, cancel, pressure input, undo and redo. These comparisons do not
cover Color Dynamics on spot channels, masks or higher bit depths.

`port/check_rgb_wet_dual.py` checks 390 seeded RGB8 workflows, including
both Wet Edges curves, ten Dual Brush mask modes, independent spacing,
relative size, rotated elliptical secondary tips, scatter, pressure,
texture, color, selection and erasing. `port/check_native_wet_dual.py`
checks 80 more RGB8, Gray8, Lab8 and CMYK8 workflows including component
targets. Comparisons cover replies, damage and bidirectional PSD samples,
plus RGB layer recomposition or native Lab and CMYK layers. This covers
computed secondary tips, not sampled bitmaps. Alt/Option+W toggles Wet
Edges; Alt/Option+D opens Dual Brush. The SDL test checks preview changes,
cancel, apply, stroke and undo and saves `test-artifacts/editor-ui-dual.bmp`.

`port/check_rgb_sampled.py` checks 284 workflows against the pinned paint
engine. These cover enlarged and reduced binary and continuous masks,
odd and even dimensions, single rows and columns, fractional sizes, angle,
roundness, flips, pressure, Wet Edges, texture, selected erasing and
independently sampled Dual Brush tips. `port/check_native_sampled.py`
adds 80 RGB8, Gray8, Lab8 and CMYK8 workflows including channel targets.
Checks include damage replies, merged PSD samples in both directions and
layer comparisons. Scripts accept normalized arrays and base64 u16 data
up to 16,777,216 pixels per tip. Each drag builds one pyramid per bitmap:
tent levels for static binary primary tips, box levels otherwise.

Alt/Option+B captures a temporary RGB composite selection or restores
the round tip. The SDL test exercises capture, settings preview, painting,
undo and reset. These checks do not establish profile-managed selection
density parity, named preset storage, tilt or projection.

`port/check_abr.py` compares 42 legacy ABR v1/v2 presets against the
pinned `read_abr` reader. The two generated libraries cover computed
tips, 8/16-bit raw and PackBits data, padding, signed bounds and angles,
Unicode and fallback names, skipped records, spacing limits and grid
reduction. The test compares decoded settings and base64 u16 samples,
then paints independently decoded brushes in each engine (126 workflows
including aliased tips, selection and erasing). It checks replies,
including sparse-stroke pitch warnings, and PSDs in both directions.
The SDL test imports a file, switches previews, cancels, reopens, applies
both tips, paints and undoes (`test-artifacts/editor-ui-abr.bmp`).

`port/check_abr_modern.py` adds eight sectioned ABR files: v6–10,
sample-only and damaged libraries, and a library written by the pinned
PhotoCraft `AbrWriter`. The 87 imported presets include nested folders,
shared sampled tips, fractional geometry, dynamic controls, computed
and sampled secondary tips, tool options and faint Flow presets. Both
section orders and subversions are exercised. The check compares mapped
fields, folder paths and samples, then runs 261 click, timed drag and
selected Eraser workflows using each reader's output, checking command
replies and PSD exchange both ways. The SDL test imports a v10 preset,
checks preview, captured options and fractional size on the live stroke,
paints and undoes (`test-artifacts/editor-ui-abr-modern.bmp`).

`port/check_abr_texture.py` compares 75 presets across four libraries,
including a PhotoCraft export. It checks ID precedence, name fallback,
shared patterns, raw and PackBits planes, offset rectangles, 8/16/32-bit
samples, gray, indexed, RGB, Lab and CMYK conversion, reduction, scale
limits and recovery from a broken block. The decoded 16-bit grayscale
tiles are compared before applying texture controls. The 225 painting
workflows compare command replies, damage and PSD samples both ways.
The desktop check previews an embedded texture, applies it, cancels a
stroke, draws again and undoes (`test-artifacts/editor-ui-abr-texture.bmp`).
The active preset keeps its shaded texture between strokes.

`port/check_abr_export.py` compares 13 source libraries (169 presets).
Pinned PhotoCraft reads both its own ABR 6.2 exports and the native Blood
exports. The test compares the resulting brushes, capture flags, names and
folders, then runs 507 dab, drag and selection-constrained eraser workflows
with PSD comparisons both ways. Mixer wet/load/mix, Sample All Layers,
wetness and mix dynamics and Protect Texture are metadata checks, not
Mixer Brush painting tests. The desktop test saves both an active brush
and its library, reopens them and checks unshaded texture samples, size,
flow, scatter count and refusal to overwrite.

The library is session-only and limited to RGB round tools. The picker
shows the innermost folder rather than a tree. One-bit texture conversion,
persistent groups and specialized tip shapes remain gaps. Export is a
conversion of supported settings, not a lossless archive of skipped
records, unknown fields, original sample resolution or custom curves.

**Mixer Brush (partial).** `port/check_mixer_brush.py` compares 310
workflows with pinned PhotoCraft. These cover wet pickup, clean and
reload state across strokes, spatial and solid sampling, selection
coverage, transparent layers, Sample All Layers, depletion, sampled tips,
wet edges, transfer dynamics and explicit rotation presence. Checks include
replies, unclipped damage, merged pixels and individual in-canvas PSD
layer channels both ways. A missing alpha plane represents opaque pixels;
RGB under zero alpha is not compared. These tests do not establish
off-canvas RGB stroke retention.

`port/check_native_mixer.py` adds 240 workflows: 24 Gray8, 60 RGB8,
60 Lab8 and 96 CMYK8. They exercise composite, single and multiple
color targets, including black ink, selections, wetness and mix controls,
solid and spatial sampling and paint carried between strokes. Checks
include the native Lab and CMYK planes and embedded profiles, not just
the rendered image. The desktop test repeats paint, cancel, undo and
Alt-click sampling on grayscale, Lab and CMYK and on an individual
RGB, Lab and CMYK component. A successful spatial sample records one
history state with unchanged pixels, per `brush_cmds/mixer_live.rs::sample`.

`port/check_mixer_layers.py` adds 172 layered CMYK8 workflows including
20 blend modes, partially transparent layers and Sample All Layers.
For separable modes the mixer composites the ink amounts before converting
the result to display color. These fixtures keep strokes inside the canvas.

`port/check_press_extent.py` compares 390 CMYK8 PSD workflows, including
negative coordinates, rasters completely outside the document, implicit
opaque backgrounds and separate transparency. It checks the merged result,
layer rectangles, four native plates and alpha, including hidden ink under
zero alpha, through both readers. Mixer Brush pickup and deposits use the
signed layer coordinates. The SDL test paints across the left edge with the
mixer and then the ordinary brush, cancels each, repeats, undoes, redoes
and reopens both PSD and layered TIFF.

`port/check_rgb_mixer_extent.py` runs 390 RGB8 PSD workflows with
the same displaced frames, including Mixer Brush pickup, Sample All
Layers, component targets and deposits. The SDL test previews a stroke
across the left edge, cancels, repeats and undoes it.

`port/check_brush_extent.py` checks 408 RGB8 and CMYK8 workflows with
one or two layers. It compares damage replies, merged samples and every
layer rectangle and plane through PSD exchange in both directions. Cases
include Eraser, component targets, selections, wet edges, sampled and dual
tips, and RGB Multiply and Dissolve. Like PhotoCraft's `paintable_area`,
ordinary strokes clip to the bounding rectangle of the canvas and the
layer's nontransparent content, not the PSD frame or tile grid. Live
replay caches that rectangle and resets changed edge samples, restoring
the original plane if a stroke grew it. Signed edits are limited to
8,388,608 changed off-canvas samples per stroke and the existing layer
storage limits. This comparison does not cover off-canvas mask strokes,
deep colour or arbitrary layer effects.

`port/check_tiff_extent.py` checks 120 TIFF and BigTIFF workflows with
two pyramid levels, with and without transparency. Both readers recover
the full signed layers from OpenShop's files. In 24 cases PhotoCraft
flattens a single locked Background despite the layers option. For those
inputs both readers are compared on the resulting canvas samples, not
on layer data absent from the file. The remaining 96 PhotoCraft files
are checked against the original layer records. Stored rectangles must
fit the existing PSD dimension and stack memory limits.

`port/check_mixer_masks.py` adds 270 workflows on Quick Mask, RGB and
CMYK layer masks, saved alpha, spot and individual Multichannel targets.
Checks include explicit and implicit targeting, sampled loads at the
canvas edge, selection weighting, channel bytes and all non-default
mask samples, including negative coordinates, through both PSD readers.
Layer-mask strokes preserve off-canvas deposits in the PSD mask rectangle.
The desktop tests cover drag, cancellation, undo and spatial sampling on
each target. The mask and single-ink benchmarks compare the mask bytes,
off-canvas mask data or ink samples and preview against full replay.

The desktop test opens the panel, checks the preview, cancels, applies
settings, drags, cancels a live stroke, repeats it, undoes and samples
(`test-artifacts/editor-ui-mixer-brush.bmp`). The benchmark compares 48
incremental updates with full replay. A moving smoothing tail can rewind
up to 32 deposits (8 MiB of pixels) and their pickup state before replay.
Working pixels use sparse 64×64 float tiles including off-canvas dabs.
The spatial tip is converted to native channels once per replay cache.
The Gray, Lab and CMYK benchmarks compare the displayed pixels, native
planes and final pickup and amount against full replay.
Limits: 4,096 working tiles, 4,194,304 pixels per footprint and 500 million
footprint pixels per stroke. This does not cover filter masks, joint
color/alpha or simultaneous all-ink targets, higher depth, or general Sample All Layers
composition through folders, clipping and adjustments.

`port/check_rgb_ellipse.py` checks 402 workflows against the pinned
engine: computed primary tips from 1 to 33 pixels, geometric hard rims,
soft profiles, supersampled thin edges, short-axis spacing and light
pressure erasing. It also exercises angle and roundness controls, seeded
flip jitter, direction and initial direction, including sampled tips and
scatter. `port/check_native_ellipse.py` adds 80 RGB8, Gray8, Lab8 and
CMYK8 workflows with dual tips and channel targets. The comparisons
include damage, PSD samples in both directions and layer checks. Tilt,
projection, stylus wheel and barrel rotation have separate checks below.

Alt/Option+R opens Brush Tip. The SDL test changes roundness and angle,
checks preview and cancel, applies pressure control, paints and undoes
the stroke (`test-artifacts/editor-ui-tip.bmp`). The renderer clips work
to the rotated ellipse's projected widths, without shrinking the damage
rectangle reported by PhotoCraft.

`port/check_rgb_stylus.py` compares 390 untimed workflows against pinned
PhotoCraft, including array and object samples, pressure provenance,
independent and legacy pose overrides, tilt, rotation and wheel controls,
smoothed rotation across zero, tilted short-axis spacing, projected
round, flat and sampled tips, selection, erasing and one-pixel brushes.
`port/check_native_stylus.py` adds 80 RGB8, Gray8, Lab8 and CMYK8 cases
including component targets. Both check replies, damage and bidirectional
PSD samples. The SDL test checks the Alt/Option+U Brush Pose preview,
cancel, apply, paint and undo (`test-artifacts/editor-ui-stylus.bmp`).
Fixed poses and scripted axes are not live tablet tilt, wheel or barrel
capture.

`port/check_rgb_smoothing.py` checks 370 workflows against the pinned
engine with timed mouse and pen input, simultaneous reports, held
points, interrupted curves, 50 ms catch-up steps, release, zoom-adjusted
Pulled String, speed spacing and its untimed fallback. Cases include
sampled and dual tips, selection, pressure, angle control and erasing.
`port/check_native_smoothing.py` adds 80 RGB8, Gray8, Lab8 and CMYK8
workflows including component targets. Checks compare replies, damage
and PSD samples in both directions.

Alt/Option+M opens Smoothing. The SDL test exercises preview, cancel,
apply, delayed movement, a synthetic hold, catch-up on release and a
single undo (`test-artifacts/editor-ui-smoothing.bmp`). The event loop
uses a timeout while a timed stroke is catching up or building up.

`port/check_rgb_airbrush.py` checks 330 workflows covering the double
initial deposit, stationary pressure changes, moving strokes, delayed
input, smoothing, speed spacing, scatter, sampled tips, Dual Brush,
Fade and Eraser hardness. `port/check_native_airbrush.py` adds 80
RGB8, Gray8, Lab8 and CMYK8 workflows including component targets.
Both compare replies, damage and PSD samples in both directions.
The Alt/Option+M desktop check changes rate and flow, holds without
movement, cancels, then repeats and undoes the whole stroke
(`test-artifacts/editor-ui-airbrush.bmp`). Synthetic timestamps do not
measure live tablet latency or real-time frame delivery.

The desktop round brush replays only 64x64 tiles intersecting changed dabs
in the old or new smoothed tail. A native test compares each update against
full replay for five modes, including a textured pressure stroke.
`--bench-inks` times 48 pointer updates each for plain, textured,
scattered, color-dynamic, wet dual, sampled, elliptical, projected,
timed, airbrush and 1024×1024 embedded texture strokes with
both paths and checks identical final pixels. The SDL self-test exercises
mode switching, cancellation, painting, erasing and undo/redo.

### Painting into channels

`port/check_ink_paint.py` runs 225 workflows against the pinned
`photocraft-engine-paint` session: 152 solid fills and 73 round Brush or
Eraser strokes. It compares **all** PSD planes, RGB preview bytes and
command replies, including damage rectangles. Targets include a single
ink, the two alpha polarities, and all inks after RGB separation. Cases
cover fractional opacity, antialiased ellipse and rectangular selections,
off-canvas paths, smoothing, dab spacing, flow, hardness, explicit and
point-derived seeds. All samples, previews and replies matched.

The desktop uses a single history entry for a drag. On pointer motion the
editor restores previously touched 64×64 tiles before replaying the
smoothed path, so overlaps do not reapply the stroke's opacity. The
headless test checks a four-point drag, undo/redo, Eraser cancellation,
foreground/background fills and PSD reopen. `--bench-inks` times the
tile reset and preview reprint separately, not the complete gesture.

Scope: 8-bit Multichannel, default RGB and working gray, normal round
strokes with untimed XY samples. Solid fills cover Normal, Multiply,
Screen, Overlay, Hard Light, Difference, Exclusion, Darken and Lighten.
No sampled tips, dynamics, pressure, symmetry, timed smoothing, history
fill, content-aware fill, general brush presets or complete Channels panel.

### Channels panel and selection exchange

`port/check_channels.py` compares 157 workflows against the pinned
PhotoCraft paint session. Fixtures start with RGB8, six mixed planes or
a single ink. They exercise creation, duplication, inversion, renaming,
reordering, deletion, visibility, targeting, display options, selection
save/load and RGB extra-channel painting. Checks cover list replies,
selection results saved back to planes, names, display records and every
extra sample in Blood exports and re-exports of PhotoCraft PSDs. RGB
fixtures also check that the source RGB planes survive Blood edits.

The headless desktop test covers the View menu, selection transfers,
rename, copying, reordering, deletion, spot fill and stroke, undo/redo
and PSD reopen. These tests do not establish pixel parity for panel
overlays. Scope is same-document RGB8 and flat Multichannel with up to
16 extra planes (16 total in Multichannel). Channel split/merge, cross-document transfers and linked
alpha editing are outside this comparison.

### RGB component editing

`port/check_components.py` compares 384 workflows on an opaque RGB8
fixture. Cases cover component names and indices, Shift targeting,
independent visibility, explicit paint overrides, strokes, erasing,
selected and full fills, and extracting component values into selections
and duplicate channels. The check compares `channel.list` and operation
replies (the batch target setter is silent), every merged RGB byte and
every extra plane. The pinned PhotoCraft engine also reads and re-exports
each Blood PSD, and Blood reads and re-exports each reference PSD.

The desktop test covers a two-component fill, a single-component drag,
visibility, history, copying and loading. Native tests separately check
partial alpha, layer locks and untouched layers. Component drag replay
uses the undo raster for touched tiles; a uniform run stays compressed.
`--bench-inks` compares direct and table-based red + blue Overlay fills
at 1920x1080, checking every output pixel.

Limits: visible raster targets, solid fills and round strokes as above.
The script composite paint path requires opaque pixels. No differential
claim for partially transparent layers, component-specific filters or transforms, or exact screen color proofing.

### Joint RGB/alpha strokes and Merge Spot

`port/check_joint.py` exercises 377 workflows against the pinned paint
session. It compares list and edit replies, merged RGB bytes where
applicable, extra planes and PSD re-import in both applications.
The 258 joint workflows cover targeting in either order, changing the
RGB subset, matching and nonmatching paint overrides, visibility,
selection clipping, Eraser, fills, moving or deleting channels, Quick
Mask transitions and conversion to a spot. Brush and Eraser share one
coverage pass for both targets, with separate alpha and RGB swatches.

The 119 spot workflows include 12 two-layer RGB inputs and 11 starting
with or converting to Multichannel. RGB flattening uses the
rust2blood-generated merge function from `port/channel_math.rs`.
`--bench-inks` compares full-density table and direct paths at 1080p,
excluding layer composition and undo. Partial densities use the direct
path. Multichannel is checked by remaining stored plates, not by
claiming an embedded flattened RGB layer in a mode-7 PSD.

Desktop tests exercise a joint drag, one-step undo/redo, Eraser
cancellation, composite fill and guarded spot merge/undo. Native tests
cover invalid targets and last-plate protection. Joint editing is limited
to one alpha plus RGB8 or Lab8 on the Background, not arbitrary layers.
The spot tests do not establish compatibility for every layer style,
transparency or color profile. Merge Spot is distinct from assembling
grayscale documents with Merge Channels.

### Apply Image and Calculations (partial)

`port/check_calc.py` compares 198 workflows and 209 output documents
with the pinned PhotoCraft paint session. It checks replies, PSD
mode, channel count, merged and extra plane bytes and reopened
channel lists, including re-export in both directions. Selection
cases save the result into an alpha plane for comparison. Cases cover
RGB8 and Gray8, explicit and inferred targets, partial layers, inverted
sources, opacity, cross-tab masks, spot and Quick Mask writes, Add and
Subtract, and all three Calculations results. The desktop test uses
the File menu, changes sources, applies, undoes, redoes and cancels.

The native Blood implementation uses rust2blood-generated scalar
operations. Calculations uses Gray Gamma 2.2 for default RGB composites;
Apply Image to alpha averages the source components. The full-strength,
unmasked RGB8 arithmetic path drops fractional levels when offset is
zero. For large opaque RGB Backgrounds with an RGB composite source,
no mask or selection, and a separable blend, the editor precomputes
all 65,536 byte pairs. `--bench-inks` compares the table (including
construction) with direct Soft Light on 1920x1080 pixels. This excludes
source compositing, history and file I/O.

The desktop previews Calculations as grayscale from the one-ink output,
independent of destination. Apply Image previews the raster or alpha
target and restores the original before returning. Alt+P toggles the
preview. Source planes are cached for the duration of the modal dialog;
changing a source invalidates that row. The desktop test checks pixels,
history, dirty state, preview toggling, named raster layers, vector
coverage, cancellation and commit. `--bench-inks` compares full source
reads plus preview rendering with the same blend using cached planes;
it excludes SDL upload and display.

`port/check_vector_sources.py` compares 129 workflows and 227 output
documents with PhotoCraft, including PSD exchange in both directions.
Both editors start from the same layered PSDs. Cases include vector
sources and masks for Calculations and Apply Image, channel duplication,
selection replacement and combinations, inversion, empty paths, curves
and compound paths. The path supplies raw coverage even when disabled,
feathered or partially dense. Inverted coverage uses outside-area
integration. Selection combinations quantize the new coverage before
combining it; Calculations uses floating-point coverage.

Limits: 32 Mi pixels per canvas, 8-bit raster samples, no arbitrary
profiles or deep samples. The dialog cycles same-size RGB, Gray, Lab and CMYK
tabs, individual raster layers, merged pixels and available channels.
Layered merged sources use the editor's 8-bit composite, not an
unquantized floating-point renderer. These comparisons do not establish
equivalence on arbitrary layered files.

### Cross-document channel transfers (partial)

`port/check_transfer.py` compares 116 workflows and 253 documents with
the pinned paint session. Duplicate, Save Selection and Load Selection
cover RGB8 components, composite luminosity, Gray8, alpha and spot
channels, Quick Mask copies, inversion, and selection combinations.
Tests compare command replies, tab order, PSD planes and reopened
channel lists in both directions. On RGB/Gray reopen, spot channels
start visible and ordinary alphas hidden. The desktop test checks the
tab picker, cancellation, cross-tab loads, destination undo/redo and
inverted copies into a new Gray tab.

For default sRGB, Duplicate Channel uses Gray Gamma 2.2 while Load
Selection uses the working gray (gamma 1.732). Both use the translated
D50 Y calculation. The fast path evaluates the inverse curve only for
bins whose endpoints round differently. On the development Mac, median
open + composite copy to a new document + Gray PSD save for a seeded
1920x1080 RGB noise PSD took 41 ms vs 59 ms before binning (seven
alternating runs after warm-up, including process startup). This is not
a general editor benchmark. No custom profile conversion, arbitrary
source-layer picker, deep samples or cross-size resampling here.

### Split Channels and RGB Merge Channels (partial)

`port/check_split.py` runs 40 workflows with the pinned PhotoCraft
paint session. It compares replies, tab order, size, mode, bit depth,
channel count and every merged-image sample for 64 output documents.
It also compares the PSDs after each application reads and re-exports
the other's files. Inputs include raw, RLE, ZIP and ZIP-predicted PSDs.
Cases cover reordered components, extra alpha and spot planes, Gray
brush, eraser and fill, activation and repeated split/merge. Gray PSD
output is flat; the test does not assert layer-record or profile identity.

The desktop test drives Split, fill, undo, brush, Gray PSD save/reopen
and Merge. Desktop retains inputs rather than discarding unsaved edits;
batch follows PhotoCraft source removal. Native tests reject repeated
indices, wrong dimensions, layered split inputs, non-gray samples and
truncated data. No deep samples, layered grayscale
editing, resolution preservation, or desktop source picker.

### Coated CMYK8 (partial)

`port/check_cmyk.py` compares 113 workflows and 149 documents with
PhotoCraft 364af956. It checks command replies, merged samples, native
layer plates and ICC payloads, including each editor reopening and
exporting the other's PSDs. Cases include black-only artwork, random
plates, four PSD compression methods, sRGB conversions, all 24 plate
orders, Gray edits, alpha/spot extras, channel visibility, targeting,
duplication and selection. Split preserves stored tones; selection and
duplication sample via working RGB, so are not substitutes for Split.

`port/check_cmyk_paint.py` compares another 332 workflows and 338
documents, including all 15 plate combinations, selection edges,
seeded brush, eraser, 27 fill modes including Normal and Dissolve,
explicit process inks, alpha and spot preservation, and edits between
mode conversions or split/merge. Normal fills with explicit inks mix
densities, not a round trip through display RGB. The brush applies
dither to ink values before converting to PSD tones. Joint alpha and
process targeting is unavailable, as in the reference.

The SDL test converts, isolates Black, fills, undoes, cancels and
commits brush gestures, checks the untouched C/M/Y plates, saves,
reopens, restores the composite, splits, merges, converts to RGB and
undoes. The brush benchmark checks identical plates and RGB preview
with and without profile reuse over 12 brush passes. The ink benchmark
compares direct and cached display transforms on 16-pixel runs, not
arbitrary photos or end-to-end PSD load times. These comparisons cover
opaque single-raster or flattened CMYK8 with no profile or the built-in
Coated profile.

#### Transparent CMYK raster layers (partial)

`port/check_press_layers.py` compares 243 workflows with PhotoCraft
364af956, including native C/M/Y/K and layer transparency, names,
visibility, opacity, blend modes and merged samples after exchanging PSDs
in both directions. It compares newly painted crops at canvas coordinates
and normalizes session-specific layer allocation IDs. The suite includes
20 separable layer modes, 1–3 raster layers, alpha and spot extras, new
layers, selected strokes, erasing, Normal fills and explicit ink picks.
The desktop test creates a layer, cancels and commits brush gestures,
hides and restores the layer, saves, reopens and undoes the edits.

The compositor blends straight ink in strips of at most 4096 pixels,
independent of display RGB. Only the merged transparent PSD preview
uses a paper matte. `--bench-inks` compares direct and cached previews
on two layers with 16-pixel runs, checking all four plates and RGB.
This is not a general Photoshop layer importer. No
off-canvas bounds, effects, vector masks, knockout, Blend If, channel
exclusions, arbitrary profiles or higher depths. Split and mode
conversion still require a single opaque raster.

#### Image Size and Canvas Size (partial)

`port/check_image_size.py` compares 564 RGB8 workflows with PhotoCraft
364af956. It checks replies, merged planes, layer rectangles, masks,
alpha, hidden RGB and locks in both PSD directions. The first save is
compared with PhotoCraft's first save. Each application reopening the
other's file is compared with PhotoCraft reopening its own export, since
that step can introduce a Background alpha channel.

- 294 Image Size workflows cover Nearest Neighbor, Bilinear, Bicubic,
  Smoother, Sharper, Bicubic Automatic and Lanczos, including deep
  reductions, mixed axes, single-axis edits, percentages and no-ops.
- 228 Canvas Size workflows include the nine anchors, opposite odd
  offsets, relative and percentage changes, and background extensions.
- 42 more shrink the canvas, resample and expand it again, testing
  pixels outside the visible canvas. Inputs include transparent layers,
  a Background, Multiply, interior artwork and masks crossing the canvas.

The separable filter caches up to 1,048,576 horizontal RGBA samples.
Image Size resamples premultiplied colors; two-pass cubic methods round
through straight 8-bit samples between passes. Masks use Bilinear.
`--bench-inks` checks the packed nearest path against full convolution.
SDL exercises both dialogs, selection restoration, undo, redo and texture
replacement (`test-artifacts/image-size.bmp`, `canvas-size.bmp`).

`port/check_resolution.py` compares 138 additional workflows against
364af956. Besides the layer checks above, it compares the complete PSD
ResolutionInfo payload in each direction, including fixed-point rounding,
unequal input axes, missing or sub-1 ppi inputs, resolution-only changes,
point units, print-size scaling and explicit dimension overrides. Native
tests check fractional TIFF resolution round trips (flat and layered);
these are not differential TIFF tests. Resolution-only changes retain the
selection and reuse the existing texture. SDL tests cover undo and redo
both with and without changing pixel dimensions.

`port/check_details.py` checks 392 Preserve Details and Automatic
workflows against 364af956. Inputs include low-alpha fringes, transparent
color, masks outside the canvas and a locked Background. Tests cover
enlargement, reduction, mixed axes, single-axis edits, sequential edits,
tile boundaries, exact and near-2x dimensions and noise amounts from
0 to 100. The comparison includes complete stored layer and mask planes,
not just flattened previews.

The RGB8 enlargement path sharpens Lanczos output with a separable
premultiplied Gaussian. At exactly 2x on both axes it also limits ringing
before and after sharpening, ignoring clear neighbors for RGB but not
alpha. Reduce Noise uses alpha-weighted neighbors and delays writes by
one row. Sharpening caches at most 1,048,576 horizontal RGBA samples,
using column strips when a full-width halo would exceed that limit.
`--bench-inks` checks the strip and in-place paths for identical bytes.
The SDL capture is `test-artifacts/preserve-details.bmp`.

`port/check_size_styles.py` compares 306 workflows with 364af956:
192 Image Size / Canvas Size workflows and 114 independent Scale Effects
edits. It checks PSD effect dimensions, enabled flags, reference points,
pattern scales and mask feather settings exactly. It also compares
premultiplied RGBA before export, after both PSD imports, and after
changing visibility and reopening layered ZIP TIFF in OpenShop. On macOS
1,408 of 1,836 comparisons matched exactly; none differed by more than
one channel level. These are not bit-exact compositor results.

Image Size retains fractional dimensions. Scale Effects rounds pixel
fields, except at 100%. Both scale hidden effects too. Raster and vector
mask feathering follow pixel dimensions independently of Scale Styles.
The SDL tests cover preview, cancellation, commit, undo and redo
(`test-artifacts/scale-effects.bmp`). Resource limits reject results above
512 px for shadow, glow, satin and bevel sizes, 160 px for bevel soften,
4,096 px for strokes and 1,000,000 px for shadow distance.

`port/check_live_size.py` checks 190 workflows against 364af956: 96 shape,
60 fill and 34 imported fill cases with deliberately altered PSD pixels.
It compares saved path knots, stroke widths and paint placement, plus
renders before export, on PSD reopen and after further edits. On macOS
1,076 of 1,134 renders matched exactly; all were within one premultiplied
channel level. The SDL resize and undo capture is `test-artifacts/live-size.bmp`.

PhotoCraft writes unstroked pattern shapes without a stroke descriptor
and reads them back as vector-masked fills. OpenShop writes an explicit
descriptor to preserve shape editing. For those six cases the test
compares both editors on each file, not edits across different layer types.
Nonuniform scaling can leave an editable path rather than a live primitive.

Canvas Size also translates editable type without re-rendering imported
pixels. `port/check_type_size.py` compares 90 cases against 364af956: nine
anchors, expansion and shrinkage, point, box, vertical, mixed-face and
warped text. PSD transforms and 10,458 Work Path and shape knots matched
exactly. On macOS, 435 of 450 renders matched exactly and all were within
one premultiplied level, including post-import edits. Reversing the canvas
change after PSD and layered ZIP TIFF exchange restored all 90 original
renders byte for byte. SDL undo/redo: `test-artifacts/type-canvas.bmp`.

Image Size composes positive axis scales with editable text, after layout
and warp. `port/check_type_image.py` compares 252 workflows against 364af956
using the three bundled faces. Cases include unequal scales, repeated
resizing, resolution changes with and without resampling, replacement
text and point-based style edits. PSD transforms, run sizes and leading
matched, as did 25,348 Work Path and converted shape knots. On macOS,
1,230 of 1,260 render comparisons were exact; all were within one
premultiplied level. The SDL test resizes a mixed stack, undoes and
redoes, then clicks and edits the resized label
(`test-artifacts/type-image-size.bmp`). `--bench-type` compares full and
dirty repaints while changing both scale factors on a 4K canvas.
This does not cover rotated or sheared PSD text, missing fonts or arbitrary
point sizes. Resolution changes outside the supported local font range
(1 to 512 px) are refused before modifying the stack.

`port/check_smart_size.py` compares embedded Smart Objects against 364af956
through Image Size and Canvas Size. Cases include fractional translations,
flips, skew, perspective, preset and split mesh warps, shared sources and
masked Invert. The test checks the command reply, embedded PNG bytes,
legacy and descriptor corners, both editors' PSD reads and replacement
with a different aspect ratio after layered ZIP TIFF exchange. On macOS
518 of 525 comparisons across 75 workflows were exact; the remaining
seven differed by at most one premultiplied level. The first warp uses
the bounds of nonzero stored pixels, even if their alpha rounded down
to zero; later edits use its stored frame. PSD stores
filter pixels before mask mixing; FEid carries the unfiltered base.
The SDL undo/redo capture is `test-artifacts/smart-size.bmp`. The
`--bench-inks` check compares reused bicubic taps with direct sampling.
These checks do not cover linked files, custom interpolation kernels,
every Smart Filter or recovery of cropped filter masks outside the canvas.

The new commands support RGB8 raster, type, embedded Smart Object, shape,
fill, group and adjustment stacks without additional channels, with sides
up to 16,384 and bounded storage.
PNG/JPEG resolution and general off-canvas editing are not
verified. The legacy
`resize_image` and `resize_canvas` commands use different geometry paths.

#### Image adjustments on pixels and masks (partial)

`port/check_brightness.py` compares 720 direct Brightness/Contrast
workflows with 364af956: 324 RGB, 324 CMYK and 72 layer-mask edits.
The cases cover both curves, fractional sliders, clipped settings,
partial coverage, repeated edits and component targeting. The script
validator accepts brightness from -150 to 150 and contrast from -50
to 100, even in legacy mode. Legacy then clamps brightness to ±100.
The desktop legacy slider can also lower contrast to -100.

Modern brightness inverts a 16,384-sample curve for negative values
by retaining just two adjacent samples. Modern contrast uses two
Hermite halves. Legacy contrast uses different pivots for RGB and
composite CMYK. The full-coverage path uses packed byte lookups;
`--bench-inks` compares the result with direct floating evaluation.

#### Editable Brightness/Contrast layers (partial)

`port/check_bright_layers.py` checks 988 RGB8 and CMYK8 workflows.
The 864 imported stacks span the 27 blend modes, modern and legacy
curves, masks, Fill and clipping. Another 108 command workflows cover
creation, partial edits, masks, folders, stacked adjustments and
fractional settings. Sixteen more exercise cutoffs, reversed tag order
and edits to imported settings. Compare the live render before rounding
and the saved settings against PhotoCraft's own PSD reopen.

Legacy layers pivot at 127, not 128. Contrast 100 is a cut; RGB also
quantizes intermediate contrast values to input levels. Only exact RGB
byte samples use the cached transfer. Fractional blends retain float
inputs. `--bench-inks` compares cached and direct previews.

The reader accepts legacy `brit` alone or paired with a supported
`CgEd` descriptor. Unedited big-endian records retain their payloads
with normalized layer-block padding. Edits regenerate both blocks.
Extended Light descriptors use a separate six-control path.

#### Gradient Map (partial)

`port/check_gradient_map.py` checks 936 RGB8 and CMYK8 workflows against
364af956. It compares replies, layer and mask data, merged planes and
editable PSD `grdm` settings. The live render is compared before PSD
quantization; both reopens are compared with PhotoCraft reopening its
own file. Cases include:

- 366 layer and pixel workflows over flat, transparent, stacked, opaque
  and grouped inputs, including defaults, edits, reversal, selection,
  dither and Classic, Linear, Perceptual, Smooth and Stripes;
- 432 imported stacks (27 modes, including masked and clipped layers)
  and four edits to imported layers;
- 78 more pixel workflows including RGB channel targets and mask edits;
- 56 PSD mask workflows crossing canvas and tile boundaries. These compare
  signed rectangles, defaults and all decoded mask bytes, not a clipped
  canvas view. Cases include entirely off-canvas masks, selected edits,
  repeated dither, Invert and both directions of PSD exchange.

The UI tests add, drag and recolor a stop, change method and flags,
cancel a reset, reopen a PSD and undo. Stripes saves expanded stops,
not the named method. The indexed 97-sample bake is checked against
binary search by `--bench-inks`. Regenerate the scalar kernels with
`rust2blood module port/gm_math.rs openshopblood.gm_math`.

Whole-mask dither maps the default at (0,0), applies a 4×4 pattern to
stored 256×256 tiles and leaves absent tiles at the new default. Extra
mask samples are kept separately from the visible canvas. Native tests
cover canvas expansion, translation, duplication and history; SDL tests
exercise direct mask edits and undo/redo.

Limits: off-canvas storage uses a bounded dense rectangle, not an
unbounded sparse surface. Use Image Size rather than legacy `resize_image`
to retain extended mask samples.
Feather, warp and smart-object transforms of extended masks are not
verified against PhotoCraft. Unrecognized
method warnings, non-RGB/gray PSD stop colors, higher depths, Lab documents
and smart filters are not covered.

#### Hue/Saturation (partial)

`port/check_hue.py` compares RGB8 and CMYK8 renders, replies, layer and
mask planes, and all 100 bytes of the editable `hue2` settings after PSD
exchange in both directions. Its 884 workflows cover:

- 240 layer creations and edits including independent Master and Colorize
  settings, overlapping ranges, hard edges and fades across red;
- 432 imported stacks (27 modes), four imported edits and six fractional
  settings compared separately before and after PSD integer rounding;
- 192 raster workflows with transparency, selections and channel targets;
- ten larger RGB cases exercising packed Colorize and its fallback paths.

RGB8 range weights use separate 0.85 and 0.08 degree offsets. CMYK8
non-Colorize applies unshifted ranges to the complements of C/M/Y and
keeps K. Colorize goes through the display and separation tables instead.
Direct Hue/Saturation on a mask is rejected, as in the reference.
The packed path indexes by min/max byte pair, not their sum, to preserve
floating-point rounding. `--bench-inks` compares both packed paths with
the generic renderer. Higher depths, Lab and smart-filter records remain
unverified.

Regenerate the scalar kernels with
`rust2blood module port/hue_math.rs openshopblood.hue_math`.

#### Color and Vibrance (partial)

`port/check_vibrance.py` compares 612 workflows with 364af956: 72 RGB8
creation and layer-edit cases, 24 direct pixel edits, 432 imported stacks
across 27 blend modes in RGB8 and CMYK8, four edits of imported layers and
80 white-balance cases. The latter include explicit sRGB samples, point
samples and clipped, zoomed area averages. The comparison checks command
replies, merged samples, layer channels, masks and `vibA` descriptors, with
both implementations reopening the other's saved PSD.

Temperature and Tint precede Vibrance and Saturation. In RGB8, the modern
response tables apply when exactly one of the last two controls is nonzero
and Use Legacy is off. Direct edits use the legacy calculation. CMYK8
permits imported layers but not creation. The eyedropper tests all 40,401
integer Temperature/Tint pairs and prefers the least change from zero on
ties. Sampling styled or vector stacks and higher depths is not verified.

Reproduce the embedded responses and scalar math:

```sh
python3 port/embed_vibrance.py ../photocraft | diff -q - src/vib_blob.blood
rust2blood module port/vib_math.rs openshopblood.vib_math | sed '${/^$/d;}' | diff - src/vib_math.blood
```

#### Light layers (partial)

`port/check_light.py` compares 380 workflows with 364af956. These include
128 RGB8 creation and edit cases, 16 CMYK8 fallback cases (including
warning text), 216 imported RGB8 stacks across 27 blend modes, two edits
of imported layers and 18 cases at or above the 384-pixel analysis limit.
It checks layer records, commands and merged samples after both editors
reopen each other's PSDs. A neutral layer bypasses the linear-light
conversion. Local highlights and shadows disable the adjacent-pixel
shortcut because identical inputs can have different neighborhoods.
Only the statistics and local maps use a reduced grid; the final
adjustment is evaluated per output pixel. Higher depths, arbitrary
descriptor variants and nested groups with multiple rendering passes
remain unverified.

Reproduce the fitted tables and translated scalar kernels:

```sh
python3 port/light_tables.py ../photocraft-deps/craft-libs | diff - src/light_tables.blood
rust2blood module port/light_math.rs openshopblood.light_math | sed '${/^$/d;}' | diff - src/light_math.blood
```

`port/check_pixel_adjust.py` compares 771 workflows with 364af956.
The eleven commands are Invert, Posterize, Threshold, Levels, Curves,
Exposure, Channel Mixer, Color Balance, Selective Color, Photo Filter
and Black & White. The tests compare re-rendered PSDs in both directions
including layer samples, mask defaults and command replies:

- 132 edits on opaque, transparent and Multiply layers, including
  rectangular and antialiased selections and repeated adjustments.
- 567 single- and two-component RGB edits using explicit targets and
  the Channels panel state. Selective Color requires multiple components.
- 72 edits on RGB and CMYK adjustment-layer masks. Channel Mixer and
  Selective Color are unavailable on masks.

`port/check_ink_adjust.py` adds 858 CMYK8 workflows against the same pin:
108 composite edits, 732 edits across all 14 nonempty proper plate
subsets where permitted, and 18 Levels/Curves edits with master, cyan
and black settings. Tests use opaque, transparent and Multiply layers
and check process samples, alpha and the merged result in both directions.
Exposure and Black & White are unavailable on CMYK pixels. Composite
Threshold uses the luminance of unprofiled ink complements to choose
paper or K alone. Partial plate targets instead threshold each selected
tone. Full-coverage separable edits use a packed 256-entry lookup.
Composite Levels and Curves, Selective Color and Photo Filter mix in RGB
before reseparation, even at zero coverage. For example, in the opaque
rectangle Levels case, the reference changes 73 C, 72 M, 72 Y and 73 K
samples in the first row, which lies entirely outside the rectangle.
This is compatibility with the pin, not preservation of ink separations.

The desktop Image menu edits RGB and CMYK rasters and RGB raster masks. The
preview always starts from the unedited source. The SDL tests check
cancel, Apply before the next frame, undo, PSD reopen and selection
retention. The script path can also address a layer by ID. This does
not cover smart filters, saved alpha channels, Quick Mask, arbitrary
embedded profiles or higher-depth documents.

RGB layer and pixel commands share settings but not all quantization:
direct Levels and Curves compose continuous transfer functions before
rounding to the destination byte. Scalar channel edits use individual
tones; color edits read the original RGB triple. A rust2blood kernel
mixes through the selection. For full coverage the separable edits use
packed channel lookups; selection edges use floating samples instead.
`--bench-inks` compares both implementations on 1,048,576 unique opaque
RGB pixels and requires identical Exposure output.

#### Black & White layers and RGB8 Auto (partial)

`port/check_black_white.py` tests 574 workflows against 364af956:
432 imported RGB8 and CMYK8 stacks, 64 RGB creation and edit sequences,
four more import/edit cases, and 74 Auto queries. Cases check both PSD
directions, merged planes, layer pixels, masks, blend modes, command
replies and `blwh` descriptors. New layers are RGB only; imported CMYK
layers can be edited. A stored weight can exceed the panel limits
of -200 to 300. PSD export rounds weights, using doubles beyond the
signed 16-bit range. Unedited big-endian descriptors retain their bytes.

`image.adjustments.blackWhite.auto` samples the named or active RGB
raster or the composite below an adjustment. It ignores the selection
and the adjustment's own mask. The striped 512×256 case checks that
subsampling does not miss every other column. Blood precomputes the
two ranges per sample and reuses the unaffected histogram bins while
searching one range. `--bench-inks` checks the resulting weights against
a full histogram rebuild. Desktop tests exercise Auto, Reset, dragging,
keyboard changes, Tint, cancel, apply, PSD reopen and undo.

The raster Auto cases also check unadjusted RGB composites in all 27
blend modes over opaque and transparent backdrops. Simple RGB stacks
use straight floating-point color through the final preview or PSD
matte. The general compositor still handles complex raster stacks.
Direct pixel edits are tested separately above. Auto on smart filters,
non-RGB tint descriptors, higher depths and arbitrary profiles are not covered.

#### RGB8 and CMYK8 Photo Filter (partial)

`port/check_photo_filter.py` compares 676 workflows with 364af956.
The 432 imported stacks exercise 27 blend modes, Preserve Luminosity
on and off, masks, partial Fill and clipping. Another 180 workflows
cover creation, edits, all 20 presets, custom colors, folders, normal
CMYK blending and PSD `phfl` v2 (RGB, gray, Lab, CMYK) and v3 (XYZ).
For fractional settings the saved PSD is compared with PhotoCraft's
own reopen, not the unrounded preview. The desktop tests also exercise
dragging, keyboard adjustment, reset, cancel, apply, reopen and undo.

The final 64 cases isolate Darker Color and Lighter Color at eight
densities with new colors and source pixels, both clipped and unclipped.
With Preserve Luminosity, a one-bit transfer error can change which RGB
triple wins before CMYK separation. Cases 388–390 and 396–398 exposed
that failure. All 676 workflows now match in both directions against the
macOS reference, including layer records and exact merged samples.

The rounding target is PhotoCraft on macOS arm64. Blood reduces the
logarithm of the power result to a multiple of 1/128 octave and evaluates
a rust2blood quadratic on the residual. Native tests check weighted bit
sums for both transfer functions across all 65,536 normalized u16 inputs.
To reproduce a sum with the pinned `photocraft_color::convert` function
`f`, sum `(i+1) * u64::from(f(i as f32 / 65535.0).to_bits())` for
`i` in `0..65536u64`, once for `srgb_to_linear` and once for
`linear_to_srgb`.
This does not prove equality on all fractional inputs or with other
platforms' native powf implementations. Higher-depth documents and
arbitrary profiles are not verified.

Blood computes one D50 filter matrix per visible adjustment and uses
rust2blood-generated scale and dot products. Large RGB previews share
a 256-entry sRGB decode table only for exact byte samples; fractional
values use the direct calculation. `--bench-inks` compares the complete
1024×1024 preview with and without the table and requires identical pixels.

#### RGB8 and CMYK8 Selective Color (partial)

`port/check_selective.py` checks 587 workflows against 364af956. The 432
imported stacks cover both methods, 27 blend modes, RGB and CMYK, masks,
reduced Fill and clipping above and below an adjustment. The remaining
155 cases include single-range and multi-range edits, signed rounding,
method overrides, opacity, selection masks, nested folders, hidden layers
and repeated adjustments. Both editors reopen each other's layered PSDs.
Checks include the method, all ten `selc` records (one reserved), masks,
layer samples and recomposited output.

Blood compiles the nonzero ranges once per render. The rust2blood kernels
combine black with each color ink and accumulate the weighted changes.
Selective Color operates in display RGB even for coated CMYK stacks.
At full mask density the renderer uses the unmodified mask sample to
avoid changing fractional coverage before rounding. The SDL tests edit
multiple ranges, switch to Absolute, fine-tune values, apply, reset,
cancel, reopen the PSD and undo. Higher depths and arbitrary profiles
are not covered.

#### RGB8 and CMYK8 Color Balance (partial)

`port/check_balance.py` compares 560 workflows against 364af956. The 432
imported stacks exercise 27 blend modes, both Preserve Luminosity settings,
two color models and four masking/clipping arrangements. Another 128
workflows cover partial edits, crossed endpoints, signed rounding, masks,
opacity, visibility, groups, Normal ink stacks and multiple adjustments.
Both programs reopen each other's PSDs. Tests compare decoded `blnc`
settings, masks, layer data and recomposited channels.

Blood combines all nine sliders into three curves per render. A
rust2blood kernel joins the shadow slope to the power curve. Exact
RGB byte inputs can use precomputed samples; fractional blends take
the direct path. The Normal ink compositor applies the curves to
inverted C, M and Y and preserves K. More complex stacks go through
the coated display profile, which can change the final separated K.

The SDL tests change ranges, drag and fine-tune sliders, toggle Preserve
Luminosity, apply, reset, cancel, reopen a layered PSD and undo. The
`--bench-inks` byte-table comparison checks identical RGB previews on
1,048,576 distinct opaque pixels. Higher depths and arbitrary profiles
are not covered.

#### RGB8 and CMYK8 Channel Mixer (partial)

`port/check_mixer.py` exercises 543 workflows against 364af956. The
432 imported stacks cover two color models, monochrome and color output,
27 blend modes and four masking/clipping arrangements. The other 111
cases cover creation, partial row edits, constant offsets, bounds,
selection masks, opacity, hidden layers, folders, stacking, and Normal
ink composition. Both editors reopen each other's PSDs; the comparison
checks all four signed `mixr` records, layer data and merged channels.

The rust2blood kernel reads each row against unchanged source values.
RGB monochrome repeats the gray result. Imported CMYK monochrome writes
only black. Like PhotoCraft, the editor does not create monochrome CMYK
mixers. Eligible Normal stacks mix ink amounts before display conversion;
complex stacks separate the display color through the coated profile
before mixing. PSD merged output goes back through that profile.
The SDL tests exercise channel choice, dragging, keyboard adjustments,
apply, reset, cancel, saving, reopening and undo in both modes.

Not covered: higher depths, cross-model rows and arbitrary profiles.
The importer rejects the ambiguous legacy RGB-in-CMYK four-row layout
rather than treating the repeated red record as black.

#### RGB8 Exposure (partial)

`port/check_rgb_exposure.py` compares 484 workflows against 364af956.
Four imported Exposure settings across 27 blend modes and four stack
arrangements account for 432 cases. The other 52 exercise commands on
four documents, including partial edits, bounds, masking, opacity,
visibility and stacking with another adjustment. Both editors reopen
each other's PSDs. The checks compare the three native `expA` floats
as well as layer data, masks and recomposited channels.

Exposure uses linear light with a 2.2 transfer, a rust2blood gain/offset
kernel and a fitted shadow toe. Neutral settings bypass the toe.
For larger images the renderer tabulates exact byte inputs once per
adjustment per render. Fractional blend results still take the direct
path. `--bench-inks` compares full previews on 1,048,576 distinct opaque
pixels. The SDL test drags stops, adjusts offset and gamma, applies,
reopens the dialog, resets, cancels, saves, reopens the PSD and undoes.
This does not cover grayscale, HDR or the separate Light adjustment.

#### RGB8 editable adjustments (partial)

`port/check_rgb_adjust.py` exercises 800 workflows against PhotoCraft
364af956. It checks Invert, Posterize, Threshold, Levels and Curves
(`nvrt`, `post`, `thrs`, `levl`, `curv`). The 648 imported stacks cover
27 blend modes, six settings including pencil curves, and four arrangements:
plain, masked with reduced Fill, clipped to a raster or beneath a clipped
raster. Another 152 command sequences exercise creation, edits, selection
masks, visibility, opacity and nested folders. Both editors reopen each
other's PSDs. The checks compare decoded layers, settings, masks and
recomposited channels, with separate reopened references for settings
rounded on save.

Blood samples the RGB curves at 256 levels and rounds between channel
and master, unlike the CMYK spline path. The Threshold comparison and
white matte calculation use rust2blood. The desktop test creates and
edits Threshold, drags a blue curve, saves, reopens and undoes.
`--bench-inks` checks identical previews with and without repeated-pixel
reuse on a two-layer RGB image with Levels and 16-pixel runs. This is
not a benchmark of photographic noise or general editing latency.

These comparisons cover RGB8 raster stacks, not arbitrary combinations
with styles, vector masks, text or smart objects, nor higher depths.

#### CMYK8 Levels and Curves (partial)

`port/check_press_tones.py` compares 569 workflows with PhotoCraft
364af956. It checks merged samples, original plates, masks, replies and
native `levl` and `curv` parameters in both PSD directions. It also checks
that the duplicate `Crv ` point lists in Blood's spline exports agree
with the primary lists. The cases include all 27 blend modes, clipping
above and below adjustments, master and per-ink edits, reversed output
levels, crossed inputs, the shadow toe, splines, 256-sample pencil maps,
smoothing and fitting points. The reference renderer bypasses saved
previews; settings rounded on export are compared to a separate render
of PhotoCraft's reopened PSD.

Blood builds 4096-entry tables for C, M, Y and K. Each ink passes through
its own mapping before the master. Levels rounds each step at 8-bit
precision; CMYK splines keep fractional samples between curves. The
interpolation and toe kernels come from `rust2blood`. Editing one ink
rebuilds only that table. History keeps the settings and reconstructs
tables on demand. `--bench-inks` compares 80 Black curve table edits with
full rebuilds and checks all final samples, not end-to-end redraw time.

The desktop test creates both layers, edits Levels, drags a Black curve
point, reopens the PSD, draws and smooths a pencil map, fits points,
cancels and undoes. These checks do not establish parity for automatic
tone correction, eyedroppers, higher depths or other colour models.

#### CMYK8 Invert and Posterize (partial)

`port/check_press_adjust.py` compares 516 workflows with PhotoCraft
364af956. It checks native `nvrt` (Invert) and `post` (Posterize)
records, original plates, alpha, masks, blending, command replies and
merged samples in both PSD directions. Cases include all 27 blend
modes, adjustments clipped to pixels and pixels clipped to adjustments,
Fill, selection masks, pass-through folders, stacked adjustments and
editing imported Posterize layers. The desktop test creates both layers,
changes Posterize, saves, reopens and undoes the edits.

The oracle discards the importer's cached merged preview to force a
fresh render. Live opacity is floating point, but PSD stores it as a
byte. For those cases the initial exports must agree, then both
reopens must match a separate PhotoCraft re-render of its own export.
This does not test preservation of a third-party cached preview.

The native compositor adjusts plate brightness, rounds the result of
each unclipped adjustment to document depth and keeps coverage separate.
For a channel-mixing stack it separates the RGB backdrop before adjusting
inks and converts back before blending. `rust2blood` generates the
posterization and interpolation kernels from `port/press_math.rs`.
`--bench-inks` compares cached and direct rendering of a seven-level
adjustment over clipped Color inside a pass-through group. Higher
depths and arbitrary ICC profiles are not covered.

#### CMYK8 layer folders (partial)

`port/check_press_group.py` compares 512 workflows against PhotoCraft
364af956. It checks merged samples and the editable tree in both PSD
directions: children in order, expansion, visibility, names, clipping,
blend, opacity, Fill, native plates, alpha and mask data/settings.
The input preview is deliberately wrong so it cannot stand in for a
render. Cases cover pass-through and 27 isolated modes, nested groups,
clipping inside a group, folders as bases and as clipped layers, mask
edits, hiding, duplicating Cyan, grouping, ungrouping and painting a
new child. Replies normalize active layer IDs, not pixel values.

Blood builds sibling links once per render. Isolated groups start on
transparent pixels; pass-through groups mix the original backdrop and
the children's result using premultiplied coverage. The scalar mix is
translated by rust2blood from `port/press_math.rs`. `--bench-inks` checks
cached versus direct group rendering on a feathered, clipped stack.
The desktop test wraps, adds and fills a child, switches from pass-through
to Normal, saves, reopens, ungroups and undoes the edits.

Group commands cover the active layer, not arbitrary multi-selection,
label colours, artboards or all lock and insertion policies. Clipped
pass-through nesting has a bounded replay budget. This is not parity
for group effects or high-depth files.

#### CMYK8 clipping and layer blending

`port/check_press_clip.py` checks 700 workflows against PhotoCraft
364af956. Each side imports the other's PSD. Checks cover native plates,
layer alpha, mask samples and settings, clipping, blend mode, opacity,
Fill, Transparency Shapes Layer, Blend Clipped Layers as Group and
merged samples. Command replies normalize runtime IDs for the active
layer. The cases include all 27 PSD modes, endpoint colours, hidden
bases, two clipped members, edits, channel duplication, and creating
and releasing clips. The desktop test clips a solid layer over a
painted stroke, saves, reopens, releases via keyboard and undoes.

Grouped clips blend against an opaque copy of the base colour before
applying the base coverage. With individual clips, the compositor
mixes each result into the backdrop inside the base coverage. The six
channel-mixing modes switch the visible stack to floating RGB before
re-separation. This is not a general implementation of advanced
blending or multi-selection. PSD stores opacity and Fill as bytes;
live percentage settings can round on reopening. The benchmark
`--bench-inks` compares direct and cached rendering of a clipped Color
layer over a feathered base, checking all four plates and the display.
Repeated samples reuse results only if coverage, backdrop and group
inputs agree. Dissolve bypasses group reuse.

#### CMYK8 raster layer masks

`port/check_press_mask.py` compares 380 workflows with PhotoCraft
364af956. Each output is reopened by the other editor. Checks include
the four stored plates, layer alpha, mask samples at canvas coordinates,
default value, link and enable flags, density, feather, layer attributes
and merged samples. The suite normalizes session-specific layer IDs in
command replies. It exercises cropped masks, two masked layers, mask
creation on opaque backgrounds, selected fills and strokes, Apply Image
and Calculations, and baking disabled and feathered masks.

Mask edits preserve stored inks. Apply and From Transparency instead
follow the reference's floating RGB read/write conversion. Feather uses
density before the three box passes on each axis, then the reference's
16-bit combined coverage. `--bench-inks` compares repeated-line reuse
with direct filtering on a 1024 by 1024 rectangular mask. The desktop
test paints and cancels a mask stroke, commits it, saves and reopens the
PSD, fills the mask, and checks undo against the original stack.

#### Layered CMYK8 Apply Image and Calculations

`port/check_press_calc.py` compares 325 workflows (332 documents) with
PhotoCraft 364af956, including PSD exchange in both directions. It checks
layer samples as well as the merged result. Cases cover 25 blend choices,
all 15 explicit plate sets, selection and channel masks, alpha and spot
targets, hidden layers, cross-document sources and channel transfers.
An explicit four-plate target retains the original alpha even when the
same operation on the composite increases coverage.

Layer sources read stored ink. Merged color uses the floating-point
stack before display quantization and re-separates through the coated
profile. Merged transparency reads coverage directly. The desktop test
checks preview cancellation, commit and undo on a painted layer and
compares Calculations preview samples with the new channel. `--bench-inks`
checks repeated-pixel reuse against uncached merged source tones on a
1024 by 1024 synthetic stack with 16-pixel runs, not end-to-end UI time.

#### CMYK8 Apply Image and Calculations

`port/check_cmyk_calc.py` checks 341 workflows and 422 documents against
PhotoCraft 364af956. Cases cover all 15 plate targets, stored versus
merged source, inversion, selected regions, masks, alpha and spot
destinations, RGB/Gray/Lab exchange and new channel, selection and
document results. Checks include command reports, native and merged
PSD samples, ICC resources and re-export by each editor.

Plate samples blend as tones. A CMYK composite sent to non-CMYK pixels
multiplies the three tones by the Black tone. A single-channel destination
instead uses luminosity. Darker Color and Lighter Color cannot operate
on a whole CMYK target or in Calculations with CMYK sources.

The SDL test cancels a merged preview, applies a layer's Black plate,
checks the committed preview, creates a Calculations channel and undoes
both edits. An isolated-plate preview test also checks restoration of
the native and display buffers. The dialog caches native source layers
as four bytes per pixel and merged sources as four floats. For a full
opaque target with a native source, preserved transparency, no selection
and no mask, large images use a 65,536-entry tone-pair table. Tests check
every byte pair, including inversion. `--bench-inks` times the blend
separately from the merged preview and verifies identical results.

### Lab8 channels and PSD (partial)

`port/check_lab.py` compares 86 workflows and 128 documents against
PhotoCraft 364af956, including re-export by each editor. It checks
command replies, mode, dimensions, depth, merged and extra planes,
individual native Lab layer planes and embedded ICC bytes. Inputs cover
RAW, RLE, ZIP and ZIP-predicted data, seeded noise, saturated primaries,
reordered merges, alpha and spot extras. The layer can hold Lab values
outside the sRGB gamut. PhotoCraft renders the composite and split
planes through clipped sRGB; using the display bytes instead would
introduce another rounding step.

The SDL test drives Shift-Merge, PSD save/reopen, Lab and RGB menu
conversion and undo. The transfer table bypasses the power function
only for intervals whose endpoints round to the same byte. Native
tests compare 65,537 levels with direct evaluation and check rejection
of stale previews, unsupported conversions and truncation.
Scope: one full-size Lab8 raster with straight alpha, default sRGB/Lab D50 conversion.
`port/check_laba_modes.py` adds 12 workflows comparing conversion of a
translucent RGB raster to Lab, painting, erasing and filling, conversion
back to RGB and a second conversion to Lab. Merged planes and command
responses match through bidirectional PSD exchange. The Lab outputs
are also checked for native hidden color and alpha.
No custom transform, high-bit-depth or multilayer Lab parity.
PSD resource 1039 is preserved
up to 4 MiB; this does not imply custom-profile display management.

### Lab8 paint and channel controls (partial)

`port/check_lab_paint.py` compares 207 pinned workflows and 211 output
documents with the same native-plane, merged-plane, reply, profile and
bidirectional checks. Cases cover Brush and Eraser, channel targeting
and visibility, named component duplication and selection loading,
joint alpha strokes, and 19 Edit > Fill modes. Normal fill stores a
fully covered color via 15-bit levels, but mixes fractional coverage
using unrounded Lab. Other blend modes use floating-point display
colors; Dissolve thresholds each canvas position at whole-percent opacity.
These tests cover RGB swatches, not every color-picker model or tool.

The SDL test selects a, fills and undoes, then paints on the composite,
cancels a drag, commits another, reopens the PSD and undoes the stroke.
Brush replay restores native samples and preview pixels only in touched
tiles. Repeated backdrop and coverage pairs reuse the last non-normal
blend. A local macOS timing (median of eight alternating 1024-square
open, 71% Soft Light fill, PSD save runs) went from 388 to 69 ms for
16 uniform bands and stayed at 653 ms for random noise. Output files
were identical to the uncached build. This is not a PhotoCraft timing.

### Lab8 Apply Image and Calculations (partial)

`port/check_lab_calc.py` checks 225 workflows and 250 documents against
PhotoCraft 364af956, including command results, native Lab layer bytes,
merged and extra planes, ICC bytes and re-export in both directions.
Cases cover component and composite inputs, layer versus merged samples,
cross-mode sources, masks, selections, alpha and spot targets, arithmetic
and selection/channel/document results. Lab composite duplication and
selection loading use the same float luminosity path. Lab sources do not
enable the RGB8-only Add/Subtract truncation rule.

The SDL test exercises a merged preview, cancellation, layer component
preview, commit and undo plus a Calculations result. Merged samples
stay in float precision while the dialog caches sources. With no channel
overlay the preview uses one output buffer without writing to the layer.
The native test also checks restoration when a channel is isolated.
`--bench-inks` measures a 1024-square Lab Soft Light preview with and
without source extraction and checks both pictures against the commit.
It excludes opening, saving and history. The byte-pair table applies
only to packed, opaque, unmasked sources and targets, not merged Lab
floats. These Calculations comparisons cover a single opaque Lab8 layer.

### Quick Mask

`port/check_quick.py` runs 201 RGB8, single-ink and mixed Multichannel
workflows against the pinned PhotoCraft paint session. These compare
replies (including the empty-selection warning), channel views, ink
target restoration, visibility, color, opacity and polarity. Selection
and Quick Mask samples are checked through saved or duplicated channels,
including inverted copies, clipping, soft strokes, Eraser, fills and
both directions of PSD exchange. The RGB source planes are checked
separately. `rust2blood` translates Quick Mask fill weights and the
channel stroke's ordered interpolation and dithering in `channel_math.rs`.

The headless desktop test enters with Q, edits with a drag, switches
polarity, toggles visibility, copies the mask and exits using the panel.
It checks undo/redo, emptying the mask, and an unchanged RGB composite.
`--bench-inks` compares the packed 1920x1080 overlay with direct
source-over, not PhotoCraft's renderer. The comparison uses opaque
pixels with all 256 mask levels and all 256 grayscale backgrounds.

Limits: one active temporary mask per document. Options are per-document,
not session-wide. No comparison of overlay pixels against PhotoCraft,
live target switching, cross-document masks, full tool coverage, or
persistence of the temporary mask in PSD. Resize, crop and mode conversion
require exiting first.

## RGB8 PSD interoperability

From the OpenShop Blood root after building:

- `python3 port/check_craft_psd.py` uses Cargo and sibling `../photocraft-deps/craft-libs` at `a7a019e1a4b923a2cd3d75f367214e3d56f92c6f`. PhotoCraft's own PSD library writes and rereads fixtures for raw, PackBits, ZIP and ZIP prediction, checking layer order, pass-through grouping and merged pixels across an OpenShop round trip.
- `python3 port/check_psd.py` requires psd-tools 1.29.0 and Pillow. It independently checks offset and masked layers, nested groups, composite pixels, compression variants and low-alpha PNG transparency.

The reader normalizes layer and mask rectangles to the canvas. Off-canvas pixels are discarded. The writer now uses standard bottom-to-top ordering. Older grouped OpenShop files with the header-first layout remain readable; old ungrouped stacks have no reliable ordering marker and may appear reversed. Private adjustment records are not native Photoshop adjustments. PSB, multilayer Lab, high bit depth, arbitrary Smart Objects and unrestricted typography are not covered.

## JPEG Options and interoperability

**FILE-215-19 (partial).** The desktop save field opens a keyboard/mouse dialog with 13 quality steps, source quality inferred from the first quantizer, format controls and encoded byte count. The count reuses the encoded output up to 4 MP synchronously; larger images encode on save. The last choice lasts for the session. JSON and `convert` use PhotoCraft's different quality scales. Baseline Optimized fits Huffman tables within a single interleaved scan, as in pinned craft-libs `image-codecs/src/codecs/jpeg.rs` rather than the stale scorecard note. Progressive output uses four scans. All three encode 8-bit 4:2:0 with a white matte.

- `make test test-ui` checks round trips, truncations, a transparent matte, the dialog, mouse/keyboard selection, size on disk, cancel and reopening. See `test-artifacts/jpeg-options.bmp`.
- `python3 port/check_jpeg.py` (Pillow 12+ with libjpeg) checks randomized RGB, grayscale and CMYK images, baseline/progressive with restart markers, EXIF 1-8, sampling and quantizers for 39 exports, inferred quality and invalid settings. Mirrors the pinned CLI's `jpeg_format_chooses_the_scans` cases including exit status and no output on invalid format.
- `python3 port/check_craft_jpeg.py` (Pillow, Cargo, pinned sibling checkouts as above) builds the actual upstream quality functions and craft-jpeg. It compares import from 4:4:4, 4:2:2 and 4:2:0 sources; decodes all 39 exports; requires the formats to give identical decoded pixels at each quality; and compares a gradient against the reference encoder. Also checks all 10 PhotoCraft documentation JPEGs and four 8-bit Huffman fixtures against Pillow, plus one 12-bit fixture reduced to RGB8 against libjpeg-turbo's PPM. This does not prove bit-exact equivalence or full corpus coverage.
- On the development Mac, replacing direct matrix multiplication with paired cosine transforms and adding an 8-bit Huffman lookup reduced median open + optimized JPEG save from 262 to 220 ms for one 1920x1080 synthetic noise image. Seven alternating runs after warm-up, including startup and disk I/O; encoded bytes matched the pre-optimization build. Timing varied with system load.

No arithmetic or lossless JPEG, native 12-bit editing, managed CMYK, profile/metadata round trips, background size worker, persisted preferences or recorded action replay. Decode caps include 256 MiB of encoded bytes, 67,108,864 pixels, 201,326,592 padded coefficients and 100 scans. The entire file and coefficient buffers reside in memory. EXIF rotation is applied to pixels on import.

## RGB8 TIFF interoperability

### Lab8

Opaque and straight-alpha CIELab (8) and ICCLab (9) import into native Lab8. Signed chroma is converted only after predictor decoding. CIELab export and pyramid generation use native samples, never the clipped RGB preview. Flat copies support saved selection and spot planes. Locked backgrounds can save without a layer block. Use PSD for an unlocked named layer. Associated-alpha Lab TIFF, high-depth Lab and arbitrary ICC conversion are not supported.

`port/check_tiff_laba.py` compares 54 workflows with pinned PhotoCraft, including fully transparent samples with nonzero hidden color, brush, eraser, component targeting, selection fills, Multiply, Screen, saved alpha and spot. TIFF with transparency off uses neutral Lab white before pyramid reduction. **108** full and reduced TIFF arrays, **108** merged PSD comparisons (initial export and re-export after opening the reference), and **378** native layer reopens match exactly. Reopens count each direction of PSD exchange, PhotoCraft reading OpenShop TIFF, and OpenShop reading both sizes from both TIFF writers. The desktop test also erases, verifies hidden color, reopens a transparent BigTIFF and undoes the edit.

`port/check_tiff_lab.py` compares **74** workflows against the pinned PhotoCraft engine. 64 libtiff inputs vary chroma convention, planar vs contiguous, strips vs tiles, offset size, compression and byte order. Ten edit workflows cover brush, targeted a-channel painting, selection fill, saved masks and spots. **148** full and reduced image comparisons match exactly. Native Lab samples were checked via PSD on **296** OpenShop reopens and **148** PhotoCraft reopens. The desktop self-test paints, exports a Lab8 LZW BigTIFF pyramid, checks native samples and display on reopening, then undoes the stroke.

### CMYK8

Separated TIFF and BigTIFF use ascending C, M, Y and K samples, independent of transparency. The layer block uses the PSD inverted plate layout. Native editing and saves no longer take the flat RGB preview as the source of process colors. Layered exports round inverted float plates after optional paper matting. Reduced images average the four ink densities with alpha weights, not inverted bytes. The desktop self-test saves and reopens painted single- and two-layer CMYK documents.

`port/check_tiff_press.py` compares 72 workflows against the pinned engine and codecs. 32 inputs vary strips vs tiles, contiguous vs planar, classic vs BigTIFF and the four codecs. 40 exports start from two process layers with Multiply, opaque or translucent base, stroke, fill, mask, saved selection or spot. Includes both byte orders. PhotoCraft decoded **144/144** exact full-size and reduced IFD sample arrays. OpenShop also recovered all **144** reduced images from both writers. Cross-opening both writers' files in both engines matched layer metadata and placed process, alpha and mask planes through PSD in **160** layered and **128** flat reopens. The oracle additionally checks named channel surfaces for layered files. Native tests cover Quick Mask, spot polarity, the coated profile and associated alpha.

Scope: four process inks at 8 bits, untagged or the supported coated profile. No arbitrary CMYK profile conversion, high-depth samples or non-CMYK separated ink sets. Layer support follows the native CMYK PSD subset, not all Photoshop layer types.

### Grayscale and Bitmap

The straight RGBA8 check compares alpha everywhere and color wherever alpha is nonzero. **300/300** previews match in this representation (including the specified white matte on flat opaque exports). The separate premultiplied check below rounds the reference after float premultiplication but premultiplies the already rounded PNG bytes. This accounts for the one-level differences; retained layer planes are tested separately, including hidden color.

Normal RGB and Gray8 raster stacks use 512-pixel strips of straight float samples (8 KiB scratch), sharing the rust2blood `press_math.normal` kernel with the general layer tree. The native differential test includes partial strips, masks, opacity, hidden layers, three backgrounds, straight output, premultiplied output and white-matted PSD previews. Groups, adjustment layers, clipping and other blends stay on the general path. Run `./openshopblood --bench-inks` and look for `Normal translucent raster pair` to compare a 1024x1024 render against the tree with a byte equality check.

Gray8 raster layers, pixel masks, straight transparency and named channels can be edited and exchanged through PSD and layered TIFF. The reader places cropped grayscale planes at their layer offsets, independently of mask bounds and channel order. The brush and fill tools can now paint on blank Gray layers. The desktop split-channel test paints a new layer, saves a layered TIFF, checks the reopened sample and undoes both edits.

- `port/check_tiff_gray.py` compares 60 workflows against pinned PhotoCraft engine-paint and IO. Includes both byte orders, classic and BigTIFF, strips and tiles, Gray/GrayA including separate planes, packed 1/2/4-bit inputs, both luminance polarities, LZW, Deflate, PackBits, layer masks, fills, strokes, erasing and saved alpha. **290/300** live and reloaded preview comparisons matched exactly in premultiplied RGBA8. Ten comparisons involving strokes on a new transparent layer differed by at most one level. **108** reopens with retained layer data matched names, gray, alpha and mask samples exactly after placement on the canvas. Flat exports matted on white are checked against that matte.
- Bitmap TIFF opens as Bitmap and saves to one-bit PSD or Gray8 TIFF. Packed 2/4-bit samples expand to Gray8. Gray TIFF saves omit opaque composite alpha. Gray layer import is limited to in-canvas rasters and groups, not arbitrary adjustments or native high-depth editing. ICC preservation is not profile conversion. The RGB8 checks below are separate.

### RGB8

**FILE-215-8 (partial).** TIFF Orientation (274) is local to each directory. The decoder writes strips and tiles directly into oriented spans, including additional channel planes, without a second image-sized rotation buffer. Open leaves Adobe layered documents in stored coordinates; Load orients the composite. The picker reports Open dimensions. This does not implement general EXIF or XMP preservation.

`port/check_tiff_orientation.py` covers all eight orientations on 17 multi-page files, including packed gray, RGB, transparency, CMYK, Lab, saved and spot channels and a two-layer document. All 136 Open results matched pinned PhotoCraft's premultiplied previews exactly. Independent transpose checks cover Open and Load; TIFF save/reopen checks the rendered result. PSD comparisons also check CMYK and Lab samples and the two additional planes on the channel fixtures.

**FILE-215-7 (partial).** Native Blood reads classic TIFF and BigTIFF with either byte order, including Adobe ImageSourceData (37724) with an RGB8 Layr block. The PSD and TIFF codecs share the layer parser and PackBits writer. Desktop saves prompt for layered vs flat copy, preview compression and transparency. RGB8 flat and layered saves retain up to 16 additional planes including Quick Mask (128 Mi samples total). Tag 34377 carries channel names, RGB display settings, identifiers and Quick Mask position. Embedded RGB profile bytes (34675, up to 4 MiB) are retained without color conversion. The preview supports interleaved or planar RGB/RGBA strips and tiles, uncompressed, PackBits, LZW and zlib/Deflate input, including horizontal prediction. Output uses interleaved raw, PackBits, LZW or ZIP strips with straight alpha or a white matte; matting never changes the embedded layers.

- `make test test-ui`: grouped and masked layer round trips, truncated buffers, separate layer/preview pixels, desktop flat copy vs document save, reopening and dirty state.
- `python3 port/check_craft_psd.py`: pinned craft-tiff and craft-psd generate both byte orders, with raw, RLE, ZIP and ZIP prediction **layer channels**. A blank preview forces recomposition from the group and offset layer. The Rust readers check output tag presence, layer count and names, preview pixels and the result of reopening and flattening.
- `python3 port/check_tiff.py` (Pillow with libtiff): randomized RGB/RGBA strips, dictionary resets, predictor, ZIP output, alpha and white matte pixel comparison.
- `python3 port/stress_tiff.py` (Pillow and psd-tools): a 5000x4000 mostly solid LZW image, every output pixel checked, plus a separate 150-layer **160x64** TIFF-to-PSD workflow with names and paint samples checked. These do not match PhotoCraft's larger layered fixtures in FILE-216-2. On the development Mac a five-run median after warm-up for the first open + raw save dropped from 244 ms to 139 ms by referencing previous output spans in LZW and reconstructing predictor rows directly. Includes process startup and file I/O; not a comparison against PhotoCraft.

- `port/check_tiff_channels.py`: 28 workflows with both writers, flat and layered (112 imports per reader), raw/ZIP Blood previews, transparency on/off, Unicode names, spot polarity, mixed masks and the 16-plane limit. Both readers check channel samples against the live PhotoCraft document. Pillow separately checks sRGB profile bytes.

- `port/check_tiff_blocks.py`: libtiff generates 72 RGB8/RGBA8 cases (chunky tiles, planar strips and planar tiles, both byte orders, raw/PackBits/LZW/Deflate and horizontal prediction with LZW and Deflate). Open and Load match every premultiplied pixel against the source and pinned PhotoCraft. Two more tiled exchanges check layered alpha, spot and Quick Mask planes. Eight malformed directories are rejected. Full encoded tile padding counts toward the 512 MiB decoded sample limit. Output is still interleaved strips.
- The same script measures 49,152 separate 16x16 LZW tiles (2048x2048 RGB gradient). Reusing the LZW dictionary storage and output buffer per image reduced the development Mac median from 94.6 ms to 64.3 ms for open + uncompressed save (five runs after warm-up, process launch and file I/O included). This is an OpenShop before/after comparison, not a PhotoCraft timing.

**FILE-215-8 (partial).** Ctrl+O selects a directory; batch `open` and `load` select the default or a zero-based `tiff_page`. The directory walker supports both offset sizes, depth-first SubIFDs, thumbnail and mask classification, and main-chain default selection. It rejects cycles or damaged chains rather than silently truncating the list. Limits: 10,000 directories, 1 million total entries, 256 SubIFD pointers per directory and four SubIFD levels. The desktop test selects, cancels, reopens and verifies page dimensions and pixels. Multipage and BigTIFF opens suggest a separate single-page filename and refuse a save back to the source path.

`port/check_tiff_pages.py` tests 32 libtiff files in both byte orders with four page selections and the default. All 160 Open and Load cases matched source premultiplied pixels; **152/160** matched pinned PhotoCraft. In eight permutations of a single 33x31 RGBA planar LZW page, the reference returned zero blue. OpenShop agrees with libtiff on the same compressed tile streams. The test isolates that difference and fails on other channel errors. Nine invalid-directory, page-range and overwrite checks also run.

**Save Image Pyramid and BigTIFF.** The writer emits classic big-endian TIFF or little-endian BigTIFF. Both byte orders remain readable. The latter matches PhotoCraft on tested desktop targets and avoids a big-endian BigTIFF header detection problem in Pillow. Direct Pillow checks cover 100 RGB/RGBA, 32 CMYK and eight grayscale BigTIFF directories without re-encoding. Optional reduced levels use alpha-weighted samples from the preceding level, rounding odd dimensions up and stopping at a maximum side of 64. A matte is applied before the first reduction. Only the full-size directory carries layers and named planes. ZIP and LZW use horizontal prediction (legacy `tiff_zip` retains plain ZIP). The LZW writer uses a fixed 32 KiB phrase table per image level, reused across strips.

`port/check_tiff_pyramid.py` compares 128 exports against pinned PhotoCraft, with and without layers, transparency and BigTIFF, across all four codecs. Includes a 65×1 input, odd dimensions, random partial alpha, five saved planes and multiple strips. PhotoCraft decoded 328 exact full-size and reduced previews, and OpenShop checked those pixels from both writers. CLI checks compare output bytes and extract reduced levels. The desktop test writes and reopens a layered LZW BigTIFF pyramid. Native tests include the LZW end-code boundary and inline ICC retention.

No output of multiple independent pages, ICC conversion, non-RGB ink display records or arbitrary metadata round trip. Input is read into memory before parsing; TIFF buffers over 512 MiB are rejected. ZIP output compresses one strip at a time but keeps the encoded file in memory.

## Unverified or incomplete

The upstream tools, UI, text, file compatibility, automation, reliability, distribution and bug scorecards need per-row command, UI and test evidence. Major gaps include advanced typography, high-depth and colour-managed surfaces, GPU rendering, RAW and broader layered document interchange, large-document stress testing, advanced selections and retouching, and a verified Windows build. Treat all uncovered workflows as unverified.
