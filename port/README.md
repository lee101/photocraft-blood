# PhotoCraft import, 2026-12-28

After building, run `python3 port/check_tiff_channels.py` with Pillow, psd-tools and Cargo. It uses the sibling PhotoCraft checkout to build a detached engine-paint oracle. Both readers reopen both writers’ flat and layered RGB8 TIFF files. Run `python3 port/check_tiff.py` separately for libtiff pixel and ICC checks.

Run `python3 port/check_tiff_blocks.py` with the same dependencies plus libtiff’s `tiffcp` to test tile and plane order against PhotoCraft and benchmark small LZW tiles.

Run `python3 port/check_tiff_orientation.py` with the block test prerequisites to compare all eight orientations against PhotoCraft. Regenerate the coordinate mapping with `rust2blood module port/tiff_orientation_math.rs openshopblood.tiff_orientation_math` (strip the trailing blank line).

Run `python3 port/check_tiff_pages.py` with the block test prerequisites to compare the default and every directory of classic TIFF and BigTIFF files. Regenerate the page classifier with `rust2blood module port/tiff_page_math.rs openshopblood.tiff_page_math` (strip the trailing blank line).

Run `python3 port/check_tiff_pyramid.py` with Pillow, psd-tools, Cargo and the sibling checkout to exchange classic and BigTIFF exports, including their reduced images. Regenerate the RGB8 averaging kernel with `rust2blood module port/tiff_level_math.rs openshopblood.tiff_level_math` (strip the trailing blank line).

Run `python3 port/check_tiff_laba.py` for transparent Lab exchange (same prerequisites as the opaque test below). `python3 port/check_laba_modes.py` checks alpha through sRGB/Lab conversions and subsequent editing against the pinned engine.

Run `python3 port/check_tiff_lab.py` with the block test prerequisites, psd-tools and libtiff’s `tiffset` to compare native Lab and reduced levels. Regenerate with `rust2blood module port/tiff_lab_math.rs openshopblood.tiff_lab_math` (strip the trailing blank line).

Run `python3 port/check_tiff_press.py` with the block test prerequisites and psd-tools for CMYK8 IFD and layer comparisons. Regenerate the separated sample math with `rust2blood module port/tiff_press_math.rs openshopblood.tiff_press_math` (strip the trailing blank line).

Run `python3 port/check_tiff_gray.py` with the block test prerequisites to exercise packed grayscale, Bitmap, Gray8 layers and transparent painting in both engines. Regenerate the sample expansion and brush math with `rust2blood module port/tiff_gray_math.rs openshopblood.tiff_gray_math` (strip the trailing blank line).

To regenerate the coated CMYK tables, set PHOTOCRAFT to a disposable
PhotoCraft 364af956 checkout with pinned dependencies. From OpenShop:

```sh
out=$(mktemp -d)
mkdir -p "$PHOTOCRAFT/crates/engine-core/examples"
cp port/coated_oracle.rs "$PHOTOCRAFT/crates/engine-core/examples/openshop_coated.rs"
(cd "$PHOTOCRAFT" && cargo run --locked -p photocraft-engine-core --example openshop_coated -- "$out")
python3 port/embed_coated.py "$out" | diff -q - src/coated_grids.blood
```

The editor uses the embedded profile and tables locally. Rust and the
reference checkout are only needed to regenerate or compare results.

Type outline conversions: compare Photoshop path records, live renders
and fill/position edits after exchanging PSDs with PhotoCraft. The timing
includes text creation, conversion and PNG export; set TYPE_LINES to
change the three-line sample.

```sh
# Requires rust2blood module support for f32 signatures.
rust2blood module port/ink_math.rs openshopblood.ink_math | sed '${/^$/d;}' | diff -u src/ink_math.blood -
python3 port/check_inks.py
python3 port/check_rgb_fill.py
python3 port/check_rgb_brush.py
python3 port/check_pencil.py
python3 port/check_native_pencil.py
python3 port/check_sponge.py
python3 port/check_sponge_targets.py
python3 port/check_focus.py
python3 port/check_focus_targets.py
python3 port/check_smudge.py
python3 port/check_presets.py
python3 port/check_clone_stamp.py
python3 port/check_healing.py
make test-ui
python3 port/check_healing_ui.py
python3 port/check_clone_stamp_ui.py
python3 port/check_presets_ui.py
python3 port/check_smudge_ui.py
python3 port/check_dodge_burn.py
python3 port/check_tone_targets.py
python3 port/check_color_replacement.py
python3 port/check_native_replacement.py
python3 port/check_replacement_brush.py
python3 port/check_background_eraser.py
python3 port/check_background_extent.py
python3 port/check_background_brush.py
python3 port/check_native_background.py
python3 port/check_magic_eraser.py
python3 port/check_magic_extent.py
python3 port/check_gray_magic.py
python3 port/check_native_magic.py
python3 port/check_lab_magic.py
python3 port/check_press_magic.py
python3 port/check_block.py
python3 port/check_native_block.py
python3 port/check_block_masks.py
python3 port/check_block_extent.py
python3 port/check_rgb_pressure.py
rust2blood module port/grain_math.rs openshopblood.grain_math | sed '${/^$/d;}' | diff -u src/grain_math.blood -
python3 port/check_rgb_texture.py
rust2blood module port/dab_math.rs openshopblood.dab_math | sed '${/^$/d;}' | diff -u src/dab_math.blood -
python3 port/check_rgb_dynamics.py
python3 port/check_rgb_scatter.py
rust2blood module port/pigment_math.rs openshopblood.pigment_math | sed '${/^$/d;}' | diff -u src/pigment_math.blood -
python3 port/check_rgb_color_dynamics.py
python3 port/check_native_color_dynamics.py
rust2blood module port/wet_math.rs openshopblood.wet_math | sed '${/^$/d;}' | diff -u src/wet_math.blood -
python3 port/check_rgb_wet_dual.py
python3 port/check_native_wet_dual.py
rust2blood module port/sample_tip_math.rs openshopblood.sample_tip_math | sed '${/^$/d;}' | diff -u src/sample_tip_math.blood -
python3 port/check_rgb_sampled.py
python3 port/check_native_sampled.py
rust2blood module port/ellipse_math.rs openshopblood.ellipse_math | sed '${/^$/d;}' | diff -u src/ellipse_math.blood -
python3 port/check_rgb_ellipse.py
python3 port/check_native_ellipse.py
rust2blood module port/stylus_math.rs openshopblood.stylus_math | sed '${/^$/d;}' | diff -u src/stylus_math.blood -
python3 port/check_rgb_stylus.py
python3 port/check_native_stylus.py
rust2blood module port/smoothing_math.rs openshopblood.smoothing_math | sed '${/^$/d;}' | diff -u src/smoothing_math.blood -
python3 port/check_rgb_smoothing.py
python3 port/check_native_smoothing.py
rust2blood module port/airbrush_math.rs openshopblood.airbrush_math | sed '${/^$/d;}' | diff -u src/airbrush_math.blood -
python3 port/check_rgb_airbrush.py
python3 port/check_native_airbrush.py
rust2blood module port/abr_math.rs openshopblood.abr_math | sed '${/^$/d;}' | diff -u src/abr_math.blood -
python3 port/check_abr.py
python3 port/check_abr_modern.py
python3 port/check_abr_texture.py
python3 port/check_abr_export.py
rust2blood module port/mixer_math.rs openshopblood.mixer_math | sed '${/^$/d;}' | diff -u src/mixer_math.blood -
python3 port/check_mixer_brush.py
python3 port/check_native_mixer.py
python3 port/check_mixer_layers.py
python3 port/check_mixer_masks.py
python3 port/check_ink_paint.py
rust2blood module port/channel_math.rs openshopblood.channel_math | sed '${/^$/d;}' | diff -u src/channel_math.blood -
python3 port/check_channels.py
python3 port/check_quick.py
python3 port/check_components.py
python3 port/check_joint.py
python3 port/check_split.py
rust2blood module port/lab_math.rs openshopblood.lab_math | sed '${/^$/d;}' | diff -u src/lab_math.blood -
python3 port/check_lab.py
python3 port/check_lab_paint.py
python3 port/check_lab_calc.py
rust2blood module port/coated_math.rs openshopblood.coated_math | sed '${/^$/d;}' | diff -u src/coated_math.blood -
python3 port/check_cmyk.py
python3 port/check_cmyk_paint.py
python3 port/check_cmyk_calc.py
rust2blood module port/press_math.rs openshopblood.press_math | sed '${/^$/d;}' | diff -u src/press_math.blood -
python3 port/check_press_layers.py
python3 port/check_press_extent.py
python3 port/check_brush_extent.py
python3 port/check_rgb_mixer_extent.py
python3 port/check_tiff_extent.py
python3 port/check_press_mask.py
python3 port/check_press_clip.py
python3 port/check_press_group.py
python3 port/check_press_adjust.py
python3 port/check_press_tones.py
python3 port/check_rgb_adjust.py
python3 port/check_rgb_exposure.py
python3 port/check_mixer.py
python3 port/check_balance.py
python3 port/check_selective.py
python3 port/check_black_white.py
python3 port/check_pixel_adjust.py
python3 port/check_ink_adjust.py
python3 port/check_brightness.py
python3 port/check_bright_layers.py
python3 port/check_light.py
python3 port/check_vibrance.py
python3 port/check_hue.py
python3 port/check_gradient_map.py
rust2blood module port/size_math.rs openshopblood.size_math | sed '${/^$/d;}' | diff -u src/size_math.blood -
rust2blood module port/dpi_math.rs openshopblood.dpi_math | sed '${/^$/d;}' | diff -u src/dpi_math.blood -
rust2blood module port/detail_math.rs openshopblood.detail_math | sed '${/^$/d;}' | diff -u src/detail_math.blood -
rust2blood module port/style_math.rs openshopblood.style_math | sed '${/^$/d;}' | diff -u src/style_math.blood -
rust2blood module port/live_math.rs openshopblood.live_math | sed '${/^$/d;}' | diff -u src/live_math.blood -
python3 port/check_image_size.py
python3 port/check_resolution.py
python3 port/check_details.py
python3 port/check_size_styles.py
python3 port/check_live_size.py
# Strict, including Darker/Lighter Color ties. Reference: macOS arm64.
python3 port/check_photo_filter.py
python3 port/check_press_calc.py
python3 port/check_transfer.py
rust2blood module port/calc_math.rs openshopblood.calc_math | sed '${/^$/d;}' | diff -u src/calc_math.blood -
python3 port/check_calc.py
python3 port/check_vector_sources.py
./openshopblood --bench-inks
rust2blood module port/palette_math.rs openshopblood.palette_math | sed '${/^$/d;}' | diff -u src/palette_math.blood -
python3 port/check_palette.py
./openshopblood --bench-palette
rust2blood module port/type_mask_math.rs openshopblood.type_mask_math | sed '${/^$/d;}' | diff -u src/type_mask_math.blood -
rust2blood module port/type_rotate_math.rs openshopblood.type_rotate_math | sed '${/^$/d;}' | diff -u src/type_rotate_math.blood -
rust2blood module port/type_cluster_math.rs openshopblood.type_cluster_math | sed '${/^$/d;}' | diff -u src/type_cluster_math.blood -
python3 port/type_compose_table.py | diff -u src/type_compose_table.blood -
# Optional regeneration check with Debian fonts-dejavu-core 2.37-8:
python3 port/embed_fallback.py /usr/share/fonts/truetype/dejavu | diff -q src/type_fallback_fonts.blood -
rust2blood module port/type_caps_math.rs openshopblood.type_caps_math | sed '${/^$/d;}' | diff -u src/type_caps_math.blood -
# Unicode 18 tables, generated with rustc 1.100.0. Rust is not needed at runtime.
tmp=$(mktemp -d)
rustc --edition 2024 port/type_caps_table.rs -o "$tmp/caps"
"$tmp/caps" | diff -u src/type_caps_table.blood -
rust2blood module port/type_optical_math.rs openshopblood.type_optical_math | sed '${/^$/d;}' | diff -u src/type_optical_math.blood -
rust2blood module port/type_bold_math.rs openshopblood.type_bold_math | sed '${/^$/d;}' | diff -u src/type_bold_math.blood -
rust2blood module port/type_baseline_math.rs openshopblood.type_baseline_math | sed '${/^$/d;}' | diff -u src/type_baseline_math.blood -
rust2blood module port/type_color_math.rs openshopblood.type_color_math | sed '${/^$/d;}' | diff -u src/type_color_math.blood -
rust2blood module port/type_mark_math.rs openshopblood.type_mark_math | sed '${/^$/d;}' | diff -u src/type_mark_math.blood -
rust2blood module port/type_path_math.rs openshopblood.type_path_math | sed '${/^$/d;}' | diff -u src/type_path_math.blood -
python3 port/check_type_path.py
python3 port/check_type_marks.py
python3 port/check_type_size.py
rust2blood module port/type_size_math.rs openshopblood.type_size_math | sed '${/^$/d;}' | diff -u src/type_size_math.blood -
python3 port/check_type_image.py
python3 port/check_type_metrics.py
python3 port/check_type_color.py
python3 port/check_type_baseline.py
python3 port/check_type_bold.py
python3 port/check_type_kerning.py
python3 port/check_type_caps.py
python3 port/check_type_cluster.py
python3 port/check_type_rotate.py
python3 port/check_type_mask.py
./openshopblood --bench-type
TYPE_PATH=1 python3 port/bench_shape.py ./openshopblood
```

Type anti-aliasing and orientation: regenerate the coverage and EngineData
helpers, then reuse the pinned editable-type oracle on all seven methods:

```sh
rust2blood module port/type_aa_math.rs openshopblood.type_aa_math | sed '${/^$/d;}' | diff -u src/type_aa_math.blood -
python3 port/check_type_aa.py
```

Warp Text: regenerate quadratic helpers, compare replies and premultiplied
pixels before and after editing, exchange PSDs, then time local repaints:

```sh
rust2blood module port/type_warp_math.rs openshopblood.type_warp_math | sed '${/^$/d;}' | diff -u src/type_warp_math.blood -
python3 port/check_type_warp.py
./openshopblood --bench-type
```

Smart Object Warp: regenerate placement math, compare direct rendering
and replacement after PSD exchange, and time a projected cylinder:

```sh
rust2blood module port/warp_place.rs openshopblood.warp_place | sed '${/^$/d;}' | diff -u src/warp_place.blood -
python3 port/check_smart_warp.py
rust2blood module port/smart_size_math.rs openshopblood.smart_size_math | sed '${/^$/d;}' | diff -u src/smart_size_math.blood -
python3 port/check_smart_size.py
rust2blood module port/smart_interp_math.rs openshopblood.smart_interp_math | sed '${/^$/d;}' | diff -u src/smart_interp_math.blood -
python3 port/check_smart_interp.py
rust2blood module port/smart_reset_math.rs openshopblood.smart_reset_math | sed '${/^$/d;}' | diff -u src/smart_reset_math.blood -
python3 port/check_smart_reset.py
python3 port/bench_modify.py --smart-warp ./openshopblood
```

Raster layer Warp: regenerate the color helpers, compare renders and PSD
exchange in both directions, and benchmark a translucent 2048x1536 layer:

```sh
rust2blood module port/warp_color.rs openshopblood.warp_color | sed '${/^$/d;}' | diff -u src/warp_color.blood -
python3 port/check_layer_warp.py
python3 port/bench_modify.py --layer-warp ./openshopblood
```

Transform Selection: regenerate the sampler helpers, compare GRAY8 masks
and replies against the pinned engine and time four moves or a Flag warp:

```sh
rust2blood module port/transform_math.rs openshopblood.transform_math | sed '${/^$/d;}' | diff -u src/transform_math.blood -
python3 port/check_transform_selection.py
python3 port/bench_modify.py --outline ./openshopblood
rust2blood module port/warp_math.rs openshopblood.warp_math | sed '${/^$/d;}' | diff -u src/warp_math.blood -
python3 port/check_warp.py
python3 port/bench_modify.py --warp ./openshopblood
```

Marquees: regenerate the coverage and subtraction helpers, compare PSD
mask planes and command replies, and time a nested ellipse selection:

```sh
rust2blood module port/marquee_math.rs openshopblood.marquee_math | sed '${/^$/d;}' | diff -u src/marquee_math.blood -
python3 port/check_marquee.py
python3 port/bench_modify.py --marquee ./openshopblood
```

Lasso: regenerate the nonzero winding transitions, check exported masks
and replies against the pinned engine, and time wide feathering:

```sh
rust2blood module port/lasso_math.rs openshopblood.lasso_math | sed '${/^$/d;}' | diff -u src/lasso_math.blood -
python3 port/check_lasso.py
python3 port/bench_modify.py --lasso ./openshopblood
```

Regenerate the soft-proof math and built-in display tables, compare RGB8
previews and command responses with the pinned engine, then time PNG previews:

```sh
rust2blood module port/proof_math.rs openshopblood.proof_math | sed '${/^$/d;}' | diff -u src/proof_math.blood -
python3 port/embed_proof.py > /tmp/proof_grids.blood
cmp /tmp/proof_grids.blood src/proof_grids.blood
python3 port/check_proof.py
python3 port/bench_proof.py ./openshopblood
```

RGB8 Color Range: regenerate the D50 matrix, compare exported GRAY8 masks
against the pinned session and time a two-sample selection through export.

```sh
rust2blood module port/range_math.rs openshopblood.range_math | sed '${/^$/d;}' | diff -u src/range_math.blood -
python3 port/check_range.py
python3 port/bench_modify.py --range ./openshopblood
```

Regenerate the default coated CMYK proof grid from the pinned engine
checkout with `python3 port/embed_gamut.py > /tmp/gamut_grid.blood`, then
compare it to `src/gamut_grid.blood`. The embedded data contains 35,937
little-endian f32 Delta E values, not reference image masks. The Color
Range comparison also verifies the resulting masks and warning reports.

RGB8 Magic Wand: regenerate the signed channel-pair distance, compare with
the pinned selection session, and time twelve contiguous selections:

```sh
rust2blood module port/wand_math.rs openshopblood.wand_math | sed '${/^$/d;}' | diff -u src/wand_math.blood -
python3 port/check_wand.py
python3 port/bench_modify.py --wand ./openshopblood
```

Grow and Similar share the Modify Rust session harness. The PSD seed mask
is transferred to the selection before running the commands.

```sh
rust2blood module port/match_math.rs openshopblood.match_math | sed '${/^$/d;}' | diff -u src/match_math.blood -
python3 port/check_match.py
python3 port/bench_modify.py --similar ./openshopblood
```

Select > Modify: regenerate the border falloff helpers, compare PSD masks
with the pinned Rust session, then time a soft selection through PNG export.
The comparison uses the same checkout and Python dependencies as the path tests.
Pass a previous executable before the current one to check identical output
and compare alternating runs.

```sh
rust2blood module port/selection_math.rs openshopblood.selection_math | sed '${/^$/d;}' | diff -u src/selection_math.blood -
python3 port/check_modify.py
python3 port/bench_modify.py ./openshopblood
```

Document paths: regenerate the affine and RGB8 compositing helpers and compare the editor with the pinned engine-core session. The Python harness uses the same dependencies and checkout as the vector mask test.

```sh
rust2blood module port/path_affine.rs openshopblood.path_affine | sed '${/^$/d;}' | diff -u src/path_affine.blood -
rust2blood module port/path_mix.rs openshopblood.path_mix | sed '${/^$/d;}' | diff -u src/path_mix.blood -
python3 port/check_paths.py
python3 port/bench_paths.py ./openshopblood
rust2blood module port/trace_math.rs openshopblood.trace_math | sed '${/^$/d;}' | diff -u src/trace_math.blood -
python3 port/check_trace.py
python3 port/bench_trace.py ./openshopblood
rust2blood module port/stroke_math.rs openshopblood.stroke_math | sed '${/^$/d;}' | diff -u src/stroke_math.blood -
rust2blood module port/pencil_math.rs openshopblood.pencil_math | sed '${/^$/d;}' | diff -u src/pencil_math.blood -
rust2blood module port/block_math.rs openshopblood.block_math | sed '${/^$/d;}' | diff -u src/block_math.blood -
python3 port/pencil_rim.py ../photocraft | diff -u src/pencil_rim.blood -
python3 port/check_stroke.py
python3 port/bench_stroke.py ./openshopblood
rust2blood module port/shape_math.rs openshopblood.shape_math | sed '${/^$/d;}' | diff -u src/shape_math.blood -
rust2blood module port/outline_math.rs openshopblood.outline_math | sed '${/^$/d;}' | diff -u src/outline_math.blood -
rust2blood module port/ramp_math.rs openshopblood.ramp_math | sed '${/^$/d;}' | diff -u src/ramp_math.blood -
rust2blood module port/fill_math.rs openshopblood.fill_math | sed '${/^$/d;}' | diff -u src/fill_math.blood -
rust2blood module port/pattern_math.rs openshopblood.pattern_math | sed '${/^$/d;}' | diff -u src/pattern_math.blood -
python3 port/check_paint.py
rust2blood module port/overlay_math.rs openshopblood.overlay_math | sed '${/^$/d;}' | diff -u src/overlay_math.blood -
rust2blood module port/edge_math.rs openshopblood.edge_math | sed '${/^$/d;}' | diff -u src/edge_math.blood -
rust2blood module port/shadow_math.rs openshopblood.shadow_math | sed '${/^$/d;}' | diff -u src/shadow_math.blood -
rust2blood module port/contour_math.rs openshopblood.contour_math | sed '${/^$/d;}' | diff -u src/contour_math.blood -
python3 port/contour_presets.py | diff -u src/contour_presets.blood -
python3 port/check_overlay.py
python3 port/check_pattern_overlay.py
python3 port/check_edge.py
python3 port/bench_edge.py ./openshopblood
python3 port/check_shadow.py
python3 port/check_contour.py
python3 port/check_contour_lib.py
python3 port/check_satin.py
rust2blood module port/glow_math.rs openshopblood.glow_math | sed '${/^$/d;}' | diff -u src/glow_math.blood -
rust2blood module port/bevel_math.rs openshopblood.bevel_math | sed '${/^$/d;}' | diff -u src/bevel_math.blood -
python3 port/check_bevel.py
python3 port/check_stroke_emboss.py
python3 port/check_bevel_texture.py
python3 port/bench_bevel.py ./openshopblood
python3 port/check_glow.py
python3 port/bench_glow.py ./openshopblood
python3 port/bench_shadow.py ./openshopblood
python3 port/check_pattern.py
PAINT=1 python3 port/bench_shape.py ./openshopblood
PATTERN=1 python3 port/bench_shape.py ./openshopblood
TEXTURE=1 python3 port/bench_shape.py ./openshopblood
FILL_IMPORT=1 python3 port/bench_shape.py ./openshopblood
python3 port/check_shape.py
python3 port/bench_shape.py ./openshopblood
OUTLINE=1 python3 port/bench_shape.py ./openshopblood
RAMP=1 python3 port/bench_shape.py ./openshopblood
ALIGNED=1 python3 port/bench_shape.py ./openshopblood
```

For textured shapes, `shape_oracle.rs` seeds PhotoCraft's document table with its own Weave and Bricks presets plus an RGB8 PAT tile with transparency. OpenShop imports that PAT and resolves its own built-ins. The reference compares PSD shape metadata and renders a geometry edit in each editor. Four additional PSD fixtures change the placement descriptors without touching the rendered pixels. OpenShop must display the old image until edited, then match PhotoCraft after resizing the shape and editing it again in layered TIFF. `TEXTURE=1` measures the scaled, repeating ellipse fill and stroke, a move and PNG export.

`paint_oracle.rs` compares live fill creation, then imports both editors' PSDs in the pinned engine. It edits the fill in each import. OpenShop repeats both edits, saves layered ZIP TIFF, reopens and rasterizes. The five reference grids per case compare premultiplied RGBA, not compressed file bytes. Opacity-midpoint fixtures change only the PSD descriptor, so the opening and post-edit comparisons check both cache retention and regeneration. PAINT measures 12 full-canvas axis-aligned Smooth gradient changes and a PNG export at 2048x1536.

`shape_oracle.rs` executes the same command streams in PhotoCraft engine-core, imports the OpenShop PSDs and checks the reported live parameters, stroke and fill, cached rendering and new edits of a rounded rectangle and the live arrow cases. Stroke cases additionally edit the imported stroke in each engine and compare the rasterized layered-TIFF result. `check_shape.py` tests the reverse import and round-trips these edits through layered ZIP TIFF before rasterizing the rectangle. Gradient cases compare fill/stroke metadata against PhotoCraft reopening its own PSD, then edit the imported ramp (except the solid conversion control). Align Edges cases check the imported flag and exercise disabling it or changing the outline and placement after import. The benchmark accepts an optional second executable and checks identical PNG bytes.

`stroke_oracle.rs` uses engine-paint (including engine-core) to execute each stroke case on a fresh import of the same two-layer PSD. `check_stroke.py` checks the layer RGBA and mask separately, including an edit through ZIP TIFF. `bench_stroke.py` accepts a second executable for alternating timings and byte-identical PNG checks.

`trace_oracle.rs` takes the input selection from a pixel mask and discards the supplied work path before tracing in PhotoCraft. `check_trace.py` compares the PSD geometry and reloaded coverage, then moves an upstream work path through layered ZIP TIFF. Pass a second executable to `bench_trace.py` to time alternating builds and check identical PSD bytes.

`paths_oracle.rs` reads both the intermediate and final PSDs and compares actual path geometry, clipping settings and vector masks. Selection is exposed through Reveal Selection, fills through the raw layer surface. `bench_paths.py` accepts two executables for alternating trials and byte-for-byte output alpha checks.

Layer masks: `mask_alpha.rs` specializes the reference's straight-alpha multiplication to RGB8. The oracle uses the same prerequisites as Layer Fill but builds the larger `photocraft-engine-core` crate to run actual layer commands, not just PSD import/export. Run from the editor root after building:

```sh
rust2blood module port/mask_alpha.rs openshopblood.mask_alpha | sed '${/^$/d;}' | diff -u src/mask_alpha.blood -
python3 port/check_masks.py
python3 port/bench_fill.py --mask ./openshopblood
rust2blood module port/feather_math.rs openshopblood.feather_math | sed '${/^$/d;}' | diff -u src/feather_math.blood -
python3 port/check_feather.py
python3 port/bench_fill.py --feather ./openshopblood
rust2blood module port/vector_curve.rs openshopblood.vector_curve | sed '${/^$/d;}' | diff -u src/vector_curve.blood -
python3 port/check_vector.py
python3 port/bench_fill.py --vector ./openshopblood
```

`feather_math.rs` specializes the small-radius variance and extended-box endpoint weights. Native Blood applies three sliding passes per axis with repeated edge samples. The benchmark accepts a second executable for alternating runs and pixel comparisons.

`vector_curve.rs` specializes PhotoCraft's cubic evaluator to one axis. The Blood rasterizer integrates coverage in strips split at vertices and intersections. The vector oracle executes each command in the pinned engine, compares the paths read from OpenShop PSDs and supplies CPU alpha grids and a return PSD. The vector benchmark opens a two-layer PSD, inverts a feathered vector mask 20 times and saves a PNG.

Advanced blending: `blend_gray.rs` specializes PhotoCraft's gray level calculation to integer RGB8 for rust2blood. Use the same prerequisites as Layer Fill below. The oracle builds in a separate pinned clone and compares the Rust CPU renderer with batch PNGs before doing a cross-editor PSD and layered TIFF edit.

```sh
rust2blood module port/blend_gray.rs openshopblood.blend_gray | sed '${/^$/d;}' | diff -u src/blend_gray.blood -
python3 port/check_ranges.py
rust2blood module port/knockout_mix.rs openshopblood.knockout_mix | sed '${/^$/d;}' | diff -u src/knockout_mix.blood -
python3 port/check_knockout.py
python3 port/bench_fill.py --knockout ./openshopblood
```

`knockout_mix.rs` specializes premultiplied interpolation for byte channels and integer opacity. The rest of the knockout implementation is native Blood. Pass a second executable to the benchmark to alternate builds and compare the exported RGB pixels.

Layer Fill: `port/fill.rs` specializes the PSD exporter's floating-point `q255` to integer percentages for rust2blood. The renderer is native Blood. Run the following from the repository root with the editor built, a sibling PhotoCraft checkout, Rust/Cargo, Pillow and psd-tools 1.29.0:

```sh
rust2blood module port/fill.rs openshopblood.fill | sed '${/^$/d;}' | diff -u src/fill.blood -
python3 port/check_fill.py
```

This builds a test-only example in a temporary pinned clone. The Rust side calls PhotoCraft's own PSD importer, CPU renderer and exporter. Set CARGO_TARGET_DIR outside the clone to share compiled dependencies with the Smart Filter test.

Pinned [PhotoCraft revision](https://github.com/storytold/photocraft/tree/364af956a07dc1e55bced37308359ab933243d22), MIT option (see NOTICE). The manifest selects every candidate from the narrow rust2blood audit, including test helpers. Only lattice_pos from that manifest is called by the editor. See src/lut.blood for the original Blood chart and .cube implementation. Unlike PhotoCraft's floating point stack bake this uses a dedicated 8-bit chart sized to give each entry its own pixel.

Smart Filters: `fx_code.rs` expands the four ASCII input bytes of PhotoCraft’s `smart_map/import.rs::code` into unsigned arithmetic for rust2blood. The native Blood descriptor reader/writer and renderer are hand-written. From the project root with a built executable, Pillow and psd-tools 1.29.0:

```sh
rust2blood module port/fx_code.rs openshopblood.fx_code | sed '${/^$/d;}' | diff -u src/fx_code.blood -
python3 port/check_filters.py
python3 port/check_fx.py
rust2blood module port/fx_math.rs openshopblood.fx_math | sed '${/^$/d;}' | diff -u src/fx_math.blood -
python3 port/check_fx_transfer.py
rust2blood module port/fx_detail_math.rs openshopblood.fx_detail_math | sed '${/^$/d;}' | diff -u src/fx_detail_math.blood -
python3 port/check_fx_detail.py
rust2blood module port/fx_blur_math.rs openshopblood.fx_blur_math | sed '${/^$/d;}' | diff -u src/fx_blur_math.blood -
python3 port/check_fx_blur.py
python3 port/check_fx_smart_blur.py
python3 port/check_fx_wide.py
python3 port/check_fx_lens.py
python3 port/check_fx_gallery.py
python3 port/check_fx_path.py
rust2blood module port/fx_distort_math.rs openshopblood.fx_distort_math | sed '${/^$/d;}' | diff -u src/fx_distort_math.blood -
python3 port/check_fx_distort.py
python3 port/check_fx_ellipse.py
rust2blood module port/fx_rank_math.rs openshopblood.fx_rank_math | sed '${/^$/d;}' | diff -u src/fx_rank_math.blood -
python3 port/check_fx_noise.py
# Requires rust2blood module support for integer masks and shifts.
rust2blood module port/fx_extreme_math.rs openshopblood.fx_extreme_math | sed '${/^$/d;}' | diff -u src/fx_extreme_math.blood -
python3 port/check_fx_other.py
rust2blood module port/fx_custom_math.rs openshopblood.fx_custom_math | sed '${/^$/d;}' | diff -u src/fx_custom_math.blood -
python3 port/check_fx_custom.py
rust2blood module port/fx_video_math.rs openshopblood.fx_video_math | sed '${/^$/d;}' | diff -u src/fx_video_math.blood -
python3 port/check_fx_video.py
rust2blood module port/fx_pixel_math.rs openshopblood.fx_pixel_math | sed '${/^$/d;}' | diff -u src/fx_pixel_math.blood -
python3 port/check_fx_pixel.py
rust2blood module port/fx_cells_math.rs openshopblood.fx_cells_math | sed '${/^$/d;}' | diff -u src/fx_cells_math.blood -
python3 port/check_fx_cells.py
rust2blood module port/fx_stylize_math.rs openshopblood.fx_stylize_math | sed '${/^$/d;}' | diff -u src/fx_stylize_math.blood -
python3 port/check_fx_stylize.py
rust2blood module port/fx_wind_math.rs openshopblood.fx_wind_math | sed '${/^$/d;}' | diff -u src/fx_wind_math.blood -
python3 port/check_fx_wind.py
rust2blood module port/fx_tiles_math.rs openshopblood.fx_tiles_math | sed '${/^$/d;}' | diff -u src/fx_tiles_math.blood -
python3 port/check_fx_tiles.py
rust2blood module port/fx_extrude_math.rs openshopblood.fx_extrude_math | sed '${/^$/d;}' | diff -u src/fx_extrude_math.blood -
python3 port/check_fx_extrude.py
rust2blood module port/fx_oil_math.rs openshopblood.fx_oil_math | sed '${/^$/d;}' | diff -u src/fx_oil_math.blood -
python3 port/check_fx_oil.py
rust2blood module port/fx_render_math.rs openshopblood.fx_render_math | sed '${/^$/d;}' | diff -u src/fx_render_math.blood -
python3 port/check_fx_render.py
rust2blood module port/fx_flare_math.rs openshopblood.fx_flare_math | sed '${/^$/d;}' | diff -u src/fx_flare_math.blood -
python3 port/flare_tables.py | diff -u src/fx_flare_data.blood -
python3 port/check_fx_flare.py
rust2blood module port/fx_relight_math.rs openshopblood.fx_relight_math | sed '${/^$/d;}' | diff -u src/fx_relight_math.blood -
python3 port/check_fx_relight.py
rust2blood module port/fx_lighting_math.rs openshopblood.fx_lighting_math | sed '${/^$/d;}' | diff -u src/fx_lighting_math.blood -
python3 port/check_fx_lighting.py
rust2blood module port/fx_denoise_math.rs openshopblood.fx_denoise_math | sed '${/^$/d;}' | diff -u src/fx_denoise_math.blood -
python3 port/check_fx_denoise.py
rust2blood module port/fx_keycolor_math.rs openshopblood.fx_keycolor_math | sed '${/^$/d;}' | diff -u src/fx_keycolor_math.blood -
python3 port/check_fx_keycolor.py
python3 port/check_fx_repeat.py
rust2blood module port/fx_art_math.rs openshopblood.fx_art_math | sed '${/^$/d;}' | diff -u src/fx_art_math.blood -
python3 port/check_fx_art.py
python3 port/art_catalogue.py | diff -u src/fx_art_catalogue.blood -
rust2blood module port/fx_sketch_math.rs openshopblood.fx_sketch_math | sed '${/^$/d;}' | diff -u src/fx_sketch_math.blood -
python3 port/check_fx_sketch.py
```

The last two Python checks build the pinned PhotoCraft I/O and engine-core examples with Cargo in temporary local clones of ../photocraft. Set CARGO_TARGET_DIR outside the clones to reuse build artifacts. Neither runs a network listener or changes the reference checkout.

JPEG: direct translation of `jpeg_quality` in `crates/engine-core/src/cmd/file_cmds/save.rs` rejects the floating-point signature. `port/jpeg_scale.rs` expresses the bounded integer mappings for this function and `quality_from_percent` from `crates/ui-egui/src/dialogs/jpeg_options_ui.rs`. Both generated functions are used in the editor. The codec itself is native Blood. Reproduce the translation and check the mappings against the original functions:

```sh
rust2blood module port/jpeg_scale.rs openshopblood.jpeg_scale | sed '${/^$/d;}' | diff -u src/jpeg_scale.blood -
python3 port/check_craft_jpeg.py
```

Run from openshopblood with rust2blood on PATH. Use a fresh sibling checkout for reproduction:

```sh
git clone --recursive https://github.com/storytold/photocraft ../photocraft
git -C ../photocraft checkout --detach 364af956a07dc1e55bced37308359ab933243d22
rust2blood audit ../photocraft > ../photocraft.tsv
rust2blood port ../photocraft port/photocraft.tsv openshopblood > ../generated.blood
diff -u src/photocraft.blood ../generated.blood
blood check
make test test-ui
./openshopblood --bench 3
```

No Git submodules at this revision. Each unique Git source in Cargo.lock was checked out at its locked SHA and audited separately. For registry sources use Python 3.12+ and curl: `python3 port/registry.py ../photocraft ../registry-src > ../registry.tsv` with a fresh output directory. It checks archive hashes and extracts regular Rust files, not build outputs. Keep downloaded code outside the Blood package.

| Source | Audit rows | Candidates |
| --- | ---: | ---: |
| PhotoCraft | 81255 | 19 |
| craft-libs | 77965 | 49 |
| craft-ai-integrations | 3677 | 5 |
| egui | 1564 | 0 |
| harfbuzz | 47 | 0 |
| wgpu | 1701 | 0 |
| winit | 444 | 1 |
| winprint.rs | 97 | 0 |
| crates.io (876 packages) | 103673 | 17 |

Five registry rows are parse failures. The audit examines top-level free functions, not methods, macro expansions, non-Rust code or whole Cargo targets. Candidate counts are not feature coverage. The 72 dependency translations were type-checked in a separate scratch package after fixing boolean index casts in rust2blood; they are not redistributed or linked. This does not establish semantic equivalence. GPU rendering, upstream UI, RAW processing, and the rest of the upstream workspace have not been ported.

At 1024x768, radius 4, the exact separable Gaussian pass uses nine rows of RGB f32 scratch (110592 bytes instead of 9437184), plus small offset and kernel arrays. The source snapshot and output are separate. Radius >4 in the Gaussian filter still uses three box passes. All 23 reference checksums matched on both tested platforms; elapsed times varied.
