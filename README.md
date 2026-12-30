# openshopblood

Standalone pure-Blood reimplementation of [openshop](https://github.com/lee101/Openshop) — zero C engine code, using `extern service Sdl` strictly for SDL2/SDL2_ttf windowing, input, clipboard, UI font rendering, and framebuffer readback in the desktop shell.

All math (`sin`, `cos`, `tan`, `acos`, `hypot`, `exp`, `exp2`, `ln`, `pow`, `sqrt`, `floor`, `ceil`, `trunc`, `abs`), compression (`std.compress.deflate`), checksums (`std.hash.crc32`), JSON (`std.json`), file I/O (`std.sys.Fs`), timing (`std.perf.now_ns`), and BMP/PNG/JPEG/PPM/PGM/TGA/PSD/TIFF codecs are written in pure Blood with zero `libm` dependency.

## Quick Start

Use a 64-bit [Blood](https://github.com/anomalyco/blood) compiler and SDL2 + SDL2_ttf:

- macOS (tested Apple Silicon, Blood 0.0.24): `brew install sdl2 sdl2_ttf`, then `make test test-ui`.
- Linux (tested x86-64, Blood 0.0.23): install `libsdl2-dev libsdl2-ttf-dev fonts-dejavu-core` on Debian/Ubuntu, then `make test test-ui`.
- Windows x64 (cross-linked; not yet run on Windows): use a native Blood toolchain with matching SDL2 and SDL2_ttf import libraries on `LIB`, DLLs on `PATH`, and run `blood build -o openshopblood.exe`. With Python and Clang on PATH, run `python port/check_windows.py` for object checks, native build, tests, dummy UI and benchmarks. On non-Windows hosts this check stops at COFF compilation.

### Cross-build a Windows test folder from macOS or Linux

Install Blood, Clang, Zig, curl and uv. From the repository root:

```sh
uv run --script port/build_windows.py tmp/windows-x64
```

Choose a new output directory. The script verifies SHA-256 before extracting the SDL SDKs, links the executable, checks its PE headers and checks SDL imports against the two bundled DLLs. To supply the SDKs locally, add `--archives DIR` with `SDL2-devel-2.32.10-VC.zip` and `SDL2_ttf-devel-2.24.0-VC.zip` in that directory. Tested with Zig 0.17.1 on macOS and 0.15.2 on Linux.

Copy the **whole folder** to a Windows x64 machine. From a checkout there, run `python port/check_windows.py --bundle tmp/windows-x64` for the dummy SDL and checksum tests without recompiling. Launch `openshopblood.exe` separately to check the real desktop. Static PE checks do not verify runtime behavior.

The desktop Filter menu has 72 filters. Minimum, Maximum and Offset preview on raster layers. Mosaic, Color Halftone, Crystallize, Mezzotint, Pointillize, Emboss, Trace Contour, Diffuse, Wind, Tiles, Extrude, Oil Paint, Clouds, Difference Clouds, Fibers, Lens Flare, Relight, Lighting Effects, Reduce Noise, Color to Alpha, Filter Gallery, Custom, HSB/HSL and De-Interlace preview on raster layers and Smart Objects. Displace prompts for a map file; the others apply defaults to the active editable layer. Ctrl+Z undoes the edit.

### Documents and layers

Run `./openshopblood [FILE ...]` or use Ctrl+O (Cmd+O on Mac) to open files in separate tabs at their original canvas size. Ctrl+S opens the filename field; Ctrl+A clears it. **Save imported PSDs to a new path**: RGB8 layers are clipped to the canvas and unsupported records may not survive. An unsupported layered save fails rather than silently flattening.

- Ctrl+Shift+N creates a blank tab; Ctrl+N adds a layer. Ctrl+Tab / Ctrl+Shift+Tab cycle tabs. Drag to reorder or use Ctrl+W to close. Each tab keeps its own history, selection and view. Alt+wheel zooms around the pointer.
- Scroll the layer panel or wheel over the blend label to change mode. Drag a row to Copy or +Layer to duplicate, Del to remove, or another tab to copy. Ctrl+C / Ctrl+V use the editor's layer clipboard. Pasting into a different canvas centers and crops or pads the content.
- Ctrl+Alt+Shift+E stamps visible content. Ctrl+Alt+E stamps down into the lower raster without deleting the source.
- Batch `{"op":"open","path":"input.psd"}` replaces the document at native size; `load` retains its existing preview/overlay behavior. Batch stamping uses `stamp_visible` and `stamp_down`.

### JPEG and command-line conversion

Open a JPEG at its EXIF orientation. In the Save field, enter a `.jpg` or `.jpeg` path and press Enter for JPEG Options. Click a quality step and format or use **-/+** and **Tab**. Enter writes the file; Esc cancels. Up to 4 MP the dialog shows the exact encoded size. JPEG uses a white matte. Exporting layers, masks or transparency leaves the editable document open with its unsaved state intact. Use a new path: metadata, including ICC and EXIF, is not written back.

As in PhotoCraft, desktop and JSON quality use **0-12**, while CLI quality uses **1-100**:

```sh
./openshopblood convert input.psd photo.jpg --quality 84 --jpeg-format progressive
./openshopblood convert input.png output.tif --tiff-layers --tiff-compression zip --tiff-transparency on
```

```json
{"commands":[{"op":"open","path":"input.psd"},{"op":"save","path":"photo.jpg","quality":10,"jpegFormat":"progressive"}]}
```

JPEG formats: `baseline`, `optimized`, `progressive`. Conversion uses the output extension. TIFF compression supports `none`, `zip`, `lzw` or `packbits`. Add `--bigtiff` for 64-bit offsets or `--tiff-pyramid` for reduced levels. Use `--tiff-page N` to choose a zero-based input directory. See [JPEG checks and limitations](docs/photocraft-parity.md#jpeg-options-and-interoperability).

### Layered TIFF

Open an RGB8, CMYK8, Lab8 or grayscale TIFF or BigTIFF (`.tif` or `.tiff`, up to 512 MiB) with Ctrl+O. For multiple directories, use Left/Right to choose a page, Shift to jump ten, Enter to open or Esc to cancel. Both strips and tiles can use interleaved or separate color planes. Saves use interleaved strips. In the Save field enter a TIFF path and press Enter to review options. **Enter saves layers**, **F exports a flat copy** without changing the document path or clearing unsaved edits. Z cycles Raw, ZIP, LZW and PackBits preview compression. T switches between alpha and white matte, B between classic and BigTIFF, P between single and pyramid, and Esc cancels. RGB8, CMYK8 and Gray8 saves keep up to 16 additional planes (including any active Quick Mask) and embedded ICC bytes. T affects transparency, not the named channels. Use a new filename: arbitrary metadata and out-of-canvas content are not preserved.

CMYK TIFFs use native process plates rather than an RGB conversion. Layered saves preserve editable supported CMYK layers. Flat exports and reduced levels keep the four inks, plus transparency when requested. Open untagged CMYK or files with the supported coated profile; other CMYK profiles are not converted.

Opaque and straight-alpha Lab TIFFs open in Lab8 from CIELab (signed a/b) or ICCLab (offset a/b). Use **F** to export a flat CIELab copy, or Enter for a locked background. Native L, a and b samples are retained even outside the RGB display gamut. Use PSD to keep the editable layer name. With transparency off, flat copies are matted against neutral Lab white (255,128,128).

Grayscale TIFFs with 2, 4 or 8 bits per sample open in Gray8. One-bit TIFFs open in Bitmap mode; use PSD to keep one-bit data. TIFF writes those pixels as Gray8. Use layered TIFF or PSD for editable Gray8 raster layers, masks and saved channels. Brush, Eraser and Fill work on transparent Gray layers. Convert to RGB before introducing color.

Open applies each flat TIFF page's rotation or reflection to the image and saved channels. Layered TIFFs open in stored orientation to keep layers and masks aligned. Use `load` for the oriented flat preview instead. Saving an oriented image bakes in the change, so reopening it won't rotate it again.

A page opens as an independent document. Save it under a new name: output contains one full-resolution document, optionally followed by half-size levels until the longest side is at most 64 pixels. Levels keep the embedded profile and transparency setting but not layers or named channels. The picker counts from 1; batch `open` and `load` take a **zero-based** `tiff_page`, including SubIFDs in depth-first order. Omit it for the first full-resolution main page (or the first directory if none qualify). Example: `{"op":"open","path":"scan.tif","tiff_page":1}`.

Batch TIFF saves default to flat output as in PhotoCraft. The explicit `tiff_compression` setting overrides the older `tiff_zip` switch. To retain layers in a BigTIFF pyramid:
```json
{"commands":[{"op":"open","path":"input.psd"},{"op":"save","path":"output.tif","tiff_layers":true,"tiff_bigtiff":true,"tiff_pyramid":true,"tiff_compression":"lzw","tiff_transparency":true}]}
```
`open` reads the editable stack when present; `load` reads the TIFF preview into the active raster. See [TIFF test scope and limitations](docs/photocraft-parity.md#rgb8-tiff-interoperability).

### Blending Options

For a non-destructive tint, open **Layer > Blending Options > Layer Effects** and click **+ Color**. Choose Foreground or Background, or adjust RGB, opacity and mode with the step buttons (Shift changes numeric values by ten). Use the arrows to select an overlay. Color overlays paint above gradients, which paint above pattern tiles. Within each kind, the first paints on top. **On** toggles just that overlay; **All on** toggles the stack. Enter applies the whole preview as one undo step. Escape cancels it. Layer Fill can be zero while the overlay remains visible.

Choose **Drop Shadow** or **Inner Shadow** for a live shadow. Adjust distance, size, spread or choke, angle, noise and color. Turn **Global light** off for a local angle; otherwise angle edits move all linked shadows. **Knock out** hides a drop shadow behind the layer when Fill is reduced. Return to Layer Effects for RGB, blend mode and opacity. Enter commits the stack and lighting together; Escape restores both.

Batch examples: `{"op":"layer.layerStyle.globalLight","angle":-60,"altitude":62}`, `{"op":"layer.layerStyle.dropShadow","size":12,"spread":20,"distance":15}`, `{"op":"layer.layerStyle.innerShadow","useGlobalLight":false,"angle":32,"choke":10}`. Use `add:true` to stack shadows. Global light is document-scoped; PSD and TIFF store whole degrees.

Choose **Bevel** in Layer Effects for Inner, Outer, Emboss, Pillow or Stroke. **Stroke** shades the layer’s enabled stroke bands, so add a layer stroke first. Click **Smooth** to cycle through Chisel Hard and Chisel Soft. **Global light** shares angle and altitude with other linked effects. **Gloss** changes the lighting response; **Contour** enables a separate height profile and Range. Back in Layer Effects, select **Highlight** or **Shadow** to adjust each blend mode, opacity and color. Apply commits the effect and lighting together.

Batch example: `{"op":"layer.layerStyle.bevelEmboss","style":"pillow","technique":"chiselSoft","depth":180,"size":14,"soften":2,"direction":"down","useGlobalLight":false,"angle":35,"altitude":40,"glossContour":"Ring","contour":true,"contourName":"Cone","highlightOpacity":70,"shadowColor":"#432550"}`. One bevel per layer. To emboss a stroke instead, use `"style":"stroke"`.

**Texture** adds pattern luminance to the height before softening. Pick a preset or imported pattern, adjust scale and signed depth, change phase, link to the layer or invert it. Use **No texture** to remove it. Batch example: `{"op":"layer.layerStyle.bevelEmboss","style":"inner","texture":"Bricks","textureScale":75,"textureDepth":-125,"textureLink":true,"textureInvert":false}`.

Choose **Inner Glow** or **Outer Glow** for a solid or gradient halo. **Softer** blurs the edge; **Precise** uses distance from it. Inner Glow can start at the center instead. Set Size (0-250 px), Range (1-100%), Choke (inner) or Spread (outer), and Noise. **Gradient** edits color and opacity stops. Layered saves support one glow of each kind.

Batch examples: `{"op":"layer.layerStyle.innerGlow","technique":"precise","source":"center","color":"#ffc873","size":16}`, `{"op":"layer.layerStyle.outerGlow","blend":"Normal","stops":[[0,"#17b7ef"],[1,"#8343ed"]],"jitter":25}`. Jitter varies gradient color, not opacity. It applies to Normal, linear-contour gradients without noise or spread/choke, and for Inner Glow requires Softer and an edge source.

Choose **Satin** for two opposing bands of light or shade inside the layer. Adjust distance, angle and size, and toggle **Invert** to reverse the result. Example: `{"op":"layer.layerStyle.satin","distance":16,"size":15,"angle":33,"contour":"Ring","invert":false}`. Layered saves support one Satin effect.

In shadows, glows or Satin, **Contour** opens the curve editor. Use the arrows to browse presets, click the graph to add points, drag to reshape, or toggle **Corner** to break the smooth curve. **Load** appends an SHC library to the session picker and selects the first loaded curve. **Save** writes the current curve to a separate `.shc` file. These files use 8-bit coordinates. PSD and layered TIFF keep at most 16 points per contour, so reopening a complex curve can change its appearance.

Batch effects accept a preset name or a curve such as `"contour":{"name":"Peak","points":[[0,0],[0.5,1],[1,0]],"corners":[false,true,false]}`. Batch libraries last for the script. Use `layer.layerStyle.contours.new` with `name` and `contour`, `contours.delete` with a user name, `contours.load` with a path and mode `append` or `replace`, and `contours.save` with a path and optional ordered `names` array. All use the `layer.layerStyle.` prefix.

Choose **Stroke** for an editable border around the layer's visible content. Set Inside, Center or Outside, adjust width in pixels (Shift for ten, Alt/Option for a tenth), then pick FG/BG, Gradient or Pattern. The Shape Burst gradient follows the border. In batch mode use `{"op":"layer.layerStyle.stroke","position":"outside","size":24,"color":"#ef9a55"}`. For gradient strokes set `fillType` to `gradient` and optionally `style` to `shapeburst`. Pattern strokes use `fillType: "pattern"`, `pattern`, `patternScale`, `phaseX`, `phaseY` and `link`. Overprint is saved as metadata, not a print simulation.

Choose **+ Gradient** then **Edit gradient and stops** to edit Layout, Colour and Opacity. Layout offers linear, radial, angle, reflected and diamond gradients, reverse, alignment, dither, angle, scale (10–150%), interpolation and offsets. Use the Colour and Opacity tabs to select, add, remove and move stops. Shift steps by ten and Alt/Option by a tenth. Return to Layer Effects to change blend mode and opacity.

Choose **+ Tile** to add a Pattern Overlay. Cycle through document tiles and the seven built-in presets. Set scale (1–1000%), angle and X/Y phase in pixels. **Link to layer** uses the saved effects reference point or the layer’s painted bounds; an unlinked tile stays anchored to the document. **Reset phase** clears both offsets. Esc discards preview tiles as well as the style change.

Example batch commands on the active layer:

```json
[
  {"op":"layer.layerStyle.patternOverlay","pattern":"Weave","scale":150,
   "link":false,"phaseX":-2.5,"phaseY":1.5},
  {"op":"layer.layerStyle.gradientOverlay","style":"radial","scale":85,"opacity":60,
   "stops":[[0,"#1b3897"],[0.375,"#1cdabd"],[1,"#fbd04d"]],"offset":[0.0625,-0.125]},
  {"op":"layer.layerStyle.colorOverlay","color":"#ee6933","opacity":63,"blend":"Multiply"},
  {"op":"layer.layerStyle.colorOverlay","add":true,"color":"#2470ec","opacity":43},
  {"op":"layer.setEffectsVisible","index":0,"visible":false}
]
```

Use layered PSD or layered TIFF to keep overlays editable. Gradient Overlay batch offsets are fractions of the layer bounds, stop locations are fractions and opacity stops use percentages. Use `pattern.import` before the overlay command to use a PAT tile by name or ID. Batch commands can stack up to ten instances per kind, but layered PSD/TIFF supports only a single Pattern Overlay. Remove extra instances before saving or export a flattened image. Arbitrary Photoshop effect stacks are not supported.

Choose **Layer > Blending Options** for a live preview. Select Gray, Red, Green or Blue and drag either end of the **This Layer** or **Underlying Layer** bar. Alt/Option-drag to split a point for a gradual transition. Click a number or press Tab to select a half, then use Left/Right (Shift for steps of ten). Uncheck an RGB channel to keep that channel from the underlying image. Enter applies one undoable edit; Esc cancels.

Choose **Layer > Toggle Clipping** on the layer above a base. To blend each clipped layer directly against the image inside the base's coverage, select the base and turn off **Blend Clipped Layers as Group**. Save as PSD or layered TIFF to retain these settings.

Example batch command on the selected layer:

```json
{"op":"layer.layerStyle.blendingOptions","channels":[true,false,true],
 "blendIf":[{"channel":"gray","thisLayer":[12,55,190,234]},
            {"channel":"red","underlying":[40,210]}],
 "blendClippedLayersAsGroup":false}
```

Use two levels for hard black/white points or four for split points (0–255). Omitted channels retain their ranges. Use `resetBlendIf:true` to clear all ranges, `channels:[]` to re-enable all RGB channels, and `{"op":"set_clipping","value":1}` to clip the selected layer. See [coverage and limits](docs/photocraft-parity.md#advanced-blending).

### Work paths and saved paths

To trace a selection, use **Select > Work Path...** or **From Selection** in the Paths panel. The preview shows the outline at 50% coverage. Drag the tolerance slider or use the arrow keys (Shift for whole pixels). Lower values retain more detail. Enter creates or replaces the unnamed work path without changing the selection or saved paths. Esc cancels. In scripts use `{"op":"select.toWorkPath","tolerance":2.0}` (default 2 px, range 0.5–10 px).

Open **Select > Paths** and choose **Pen**. Click for corners or drag to pull out Bézier handles. Click the first point to close the outline, or leave it open. Enter commits the path, Esc cancels, and Backspace removes the last point while drawing. **Rectangle** and **Ellipse** start a work path too. A new drawing replaces the unsaved work path, so use **Save Path** first to keep it.

- Choose a row (arrows or wheel to scroll) and use **Edit Points** to move anchors or handles. Shift-click a drawing tool to add a contour to that path; Alt-click to subtract.
- **Set Clipping** tags a named path for PSD export. It does not hide pixels. Use **Vector Mask** for that, or Alt-click it to invert. **Mask to Work** copies the active layer's path.
- **Stroke layer** paints the selected path using **Brush**, **Pencil** or **Eraser**. Set the radius, opacity and hardness before opening Paths. The stroke row shows the resulting diameter. Select the pixel mask thumbnail first to **Stroke mask** instead. The selection limits painting, and one undo restores the entire stroke.
- **Make Selection** or Enter loads the selected row. Shift adds, Alt subtracts, both intersect. Outside the panel Ctrl/Cmd+Enter uses the work path or active vector mask. **Fill Foreground** and **Fill Background** paint the raster layer through the current selection.

Batch example:

```json
{"width":256,"height":256,"commands":[
  {"op":"path.set","path":{"subpaths":[{"knots":[[16,200],[130,15],[224,210]]}]}},
  {"op":"path.rename","to":"Outline"},
  {"op":"path.clippingPath.set","name":"Outline","flatness":2.5},
  {"op":"path.transform","name":"Outline","translateX":5},
  {"op":"path.fill","name":"Outline","color":"#3087CF","feather":2},
  {"op":"path.stroke","name":"Outline","tool":"brush","size":6,"hardness":0.8,"color":"#184478","opacity":90},
  {"op":"path.toSelection","name":"Outline","feather":3.5},
  {"op":"layer.vectorMask.fromPath","name":"Outline"},
  {"op":"save","path":"outline.psd"}
]}
```

Use `name:"work"` (default), a saved name, or `name:"layer"` for the active vector mask. Use `saved:true` to disambiguate a saved path called “layer”. On `path.set`, use `append:"subtract"` (or combine, intersect, exclude, join) because `op` names the batch command. Transform accepts a six-number matrix, a four-corner quad or translation/scale/angle, and optional `anchors:[[subpath,knot]]`. For `path.stroke`, `size` is the diameter (0.5–5000 px), hardness ranges from 0 to 1, opacity from 0 to 100. Use `subpaths:[0]` for just the first contour, or `target:"mask"` to edit an existing pixel mask. See [verified cases and limitations](docs/photocraft-parity.md#document-paths).

### Editable fill layers

Choose **Layer > Fill Layer...** to create a solid colour or open the active fill for editing. **+ New** adds a separate fill. The current selection becomes an editable mask on creation; with no selection the mask starts white. **Gradient...** opens the layout and stop editor. Drag either endpoint on the canvas to reposition it, or draw a new line to replace both endpoints. Use **< Fill** to change interpolation (Classic, Linear light, Perceptual, Smooth or Stripes). Apply keeps the source stops; Rasterize converts the fill to pixels and retains the mask.

```json
[
  {"op":"layer.newFillLayer.solidColor","color":"#192035"},
  {"op":"layer.fill.solidColor.set","color":"#151c35"},
  {"op":"layer.newFillLayer.gradient","method":"perceptual","style":"radial",
   "stops":[[0,"#ffde88"],[1,"#da4579"]],"transparency":[[0,100],[1,0]]},
  {"op":"gradient.fill.set","scale":85,"offset":[-15,10],"align":false},
  {"op":"save","path":"light.psd"}
]
```

**Stripes** holds each colour up to the next stop. PSD and layered TIFF preserve the steps as editable Classic stops rather than a Stripes setting. In the Alpha tab, choose the right-hand stop to adjust the midpoint of the preceding opacity segment.

Standalone gradient offsets and opacity stops are percentages. For a drag in document pixels, use `gradient.fill.create` with `from` and `to` coordinate pairs instead of colour endpoints. It reuses a visible, unlocked empty raster without masks; the menu command always adds a layer. `layer.fillBehind` inserts a solid fill beneath the active layer or its clipping base. `layer.rasterize.fill` bakes a fill without applying its mask.

### Live shapes

Choose **Layer > Live Shape...**, pick a rectangle, ellipse, line, triangle, polygon or star, then drag on the canvas. Move with the arrows (Shift for ten pixels). Enter applies; Esc cancels. Reopen the panel to change the selected shape or choose **+ New** for a separate layer. **Edit Points** changes the geometry into a free path. **Rasterize** bakes coverage into pixels.

For arrows choose **Line**, then **Start arrow**, **End arrow** or both. Use **Arrowhead settings...** to change the head width, length and concavity independently of the shaft weight. Positive concavity cuts into the head; negative values extend its back. Shift-click + or - for larger changes. **Back to line** returns to the shaft controls.

For existing artwork use **Select > Paths > Make Shape from Path** or **Select > Convert to Shape...** to trace the current selection. Conversion consumes a Work Path, not a saved path. In PSD and layered TIFF, rectangles, ellipses and lines retain supported primitive controls; triangles, polygons and stars reopen as editable paths.

Batch example (solid RGB8 fill; rectangle is x, y, width, height):

```json
[
  {"op":"shape.create","kind":"roundedRect","rect":[20,36,194,176],"radii":[11,30,42,5],"fill":"#e25725"},
  {"op":"shape.edit","move":[-5,12],"fill":"#4378e8"}
]
```

Choose **Pattern** between **FG** and **BG** in Live Shape or Stroke to texture either paint independently. Cycle the name to select a built-in or a document tile, including tiles imported from PAT. Adjust scale, angle or phase, then use **Link to layer** to follow the clipped path bounds or turn it off to anchor to the document. The pattern controls preview the shape; Enter commits both paints and Esc discards the draft.

```json
{"op":"shape.create","kind":"ellipse","rect":[12,10,220,170],
 "fill":{"pattern":"Paper Noise","scale":50},
 "stroke":{"width":9,"fill":{"pattern":"Weave","scale":200},"opacity":70}}
```

A double-headed line with 25% concavity:

```json
{"op":"shape.create","kind":"line","from":[30,180],"to":[205,45],"weight":6,"arrowStart":true,"arrowEnd":true,"arrowWidth":36,"arrowLength":42,"arrowConcavity":25,"fill":"#4378e8"}
```

### Editable shape strokes

**Layer > Live Shape... > Stroke... > Align Edges** fits the painted bounds to whole pixels, even with Stroke off. Fill and stroke move together; the original points stay editable. Toggle off to restore fractional placement. The setting travels with Copy Stroke and is saved in PSD and layered TIFF. In scripts, set `"useAlignedRendering":true` on `shape.create` or `shape.edit`.

Choose **Layer > Live Shape... > Stroke...** for a live preview. Enable Stroke and choose the foreground or background colour. Turn Fill off for an outline only. Center, Inside and Outside apply to closed shapes; open paths always use a centered stroke. Click Cap or Join to cycle styles. Shift-click a stepper for 10 units, Alt/Option-click for 0.1. **Dash pattern** accepts up to 32 alternating dash and gap lengths measured in stroke widths. A zero-length dash with a round cap makes dots.

In the stroke panel, Ctrl/Cmd+C and Ctrl/Cmd+V copy and paste a stroke, including a disabled stroke. Add Shift for the fill. Enter applies the draft in one undo step, Esc cancels. Unlike **Stroke Path**, these strokes stay editable in PSD and layered TIFF.

```json
[
  {"op":"shape.create","kind":"ellipse","rect":[25,40,190,150],"fill":null,
   "stroke":{"width":6,"color":"#2368db","cap":"round","dashes":[3,2],"align":"outside"}},
  {"op":"shape.edit","stroke":{"opacity":75,"dashOffset":-0.5}},
  {"op":"path.style.copyStroke"},
  {"op":"shape.create","kind":"rect","rect":[85,90,70,50],"fill":"#f99c66"},
  {"op":"path.style.pasteStroke"}
]
```

Set `stroke` to `null` to remove it or `stroke.dashes` to `null` to restore a solid line. Fill commands are `path.style.copyFill` and `path.style.pasteFill`.

### Gradient fills and strokes

Use **Layer > Live Shape... > Gradient...** for the fill, or **Stroke... > Gradient...** for the outline. The initial ramp uses the foreground and background. In Layout, cycle Linear, Radial, Angle, Reflected and Diamond. **Align** uses the path's control bounds instead of the document. Scale and offsets are percentages of that frame. Reverse and Dither are independent.

In Colour or Opacity, choose a stop with the arrows and add, move or remove it. For colour stops, set the foreground or background colour and adjust the midpoint of the interval leading to that stop. Shift-click a stepper for 10, Alt/Option-click for 0.1. The preview shows the live composite. Enter commits the entire shape draft, including its stroke; Esc discards it. To return to a solid paint, go back and choose Foreground or Background.

```json
[
  {"op":"shape.create","kind":"ellipse","rect":[20,30,210,175],
   "fill":{"gradient":{"style":"radial","angle":30,"scale":110,"aspectRatio":1.5,
    "stops":[[0,"#372279"],[0.375,"#fd885a"],[1,"#28cfb0"]],
    "midpoints":[0.25,0.65],"opacityStops":[[0,1],[1,0.5]],"offset":[0.125,0],"align":true}}},
  {"op":"shape.edit","gradientStop":{"paint":"fill","index":1,"color":[0.8,0.4,0.2]}}
]
```

Batch offsets are fractions of the frame, unlike the panel percentages. Use `stroke.fill` for a gradient stroke and `"paint":"stroke"` to edit one of its stops. Indices are zero-based in position order. Use opaque colours with separate opacity stops for PSD exchange.

### Vector masks

Choose **Layer > Vector Mask > Draw Ellipse** or **Draw Rectangle**, then drag on the canvas. Drag the white anchors or blue handles to adjust the outline. Press Enter to apply, Esc to cancel. Use **Edit Points** to return to a path. The layer list marks enabled paths with `[V]` and disabled paths with `[V-]`.

**Properties** previews Density and Feather separately from the layer's pixel mask. Unlink to keep the path fixed when moving content. **Rasterize to Layer Mask** combines the path with the pixel mask and removes the editable path. Save a layered PSD or layered TIFF to retain live masks.

Batch example (document coordinates, controls are absolute):

```json
{"width":256,"height":256,"commands":[
  {"op":"fill","color":4282488045},
  {"op":"layer.vectorMask.add","path":{"subpaths":[
    {"knots":[{"anchor":[20,120],"out":[10,0]},{"anchor":[220,80],"in":[160,0]},[180,220],[40,190]]},
    {"op":"subtract","knots":[[85,100],[135,100],[135,150],[85,150]]}
  ]}},
  {"op":"layer.vectorMask.edit","feather":3.25,"density":80},
  {"op":"save","path":"cutout.psd"}
]}
```

Other `layer.vectorMask.` commands: `revealAll`, `hideAll`, `enabled`, `linked`, `delete`, `moveTo` (numeric `to`, optional `copy` and `replace`). Use `edit` with a replacement `path` or `invert:true`, and `layer.rasterize.vectorMask` to bake. See [interchange limits](docs/photocraft-parity.md#vector-masks).

### Select > Color Range

Click a color on the image. Shift-click adds a sample, Alt-click subtracts
one and Backspace removes the last click. Space switches between the image
and the selection mask. White selects, gray partially selects and black
protects. Move Panel (V) lets you pick colors underneath the panel.

- Arrows change Fuzziness; hold Shift for steps of 10. Use Localized Color
  Clusters (L) after sampling to limit the effect by distance from the
  positive samples. Range is a percentage of the longer image dimension.
- Tab cycles Sampled Colors, six hue presets, Highlights, Midtones, Shadows,
  Skin Tones and Out of Gamut. Shift+Tab reverses direction. A toggles All Layers and
  I inverts the result before it combines with the old selection.
- Replace refines an active selection. Deselect first to search the entire
  image. Add can expand the selection, Sub subtracts and Keep intersects.
  Enter applies one undoable change. Escape cancels.

Batch examples (coordinates in document pixels):

```json
[
  {"op":"select.colorRange","points":[[24,36],[128,40]],"subtractPoints":[[60,22]],
   "order":["+","-","+"],"localized":true,"range":50,"fuzziness":45},
  {"op":"select.colorRange","select":"midtones","tonalRange":[90,175],
   "fuzziness":20,"mode":"intersect"}
]
```

Sampled Colors accepts `color` or `colors` as well as eyedropper points.
Use hex RGB strings or normalized RGB triples. Sampling defaults to all layers;
use `sampleAllLayers:false` for the active raster. This RGB8 implementation
assumes sRGB. Face detection is unsupported.

### View > Proof Setup and Proof Colors

Open Proof Setup to preview the current document without editing it.
Use the arrows for profiles and Tab/Shift+Tab for simulations (including
individual ink plates, legacy Macintosh RGB, protanopia and deuteranopia).
I cycles rendering intent, B toggles black point compensation and P toggles
paper simulation. Space compares with the original. Enter applies the
setup and enables proofing; Esc cancels. Toggle Proof Colors with Cmd+Y
or Ctrl+Alt+Y (Ctrl+Y remains Redo).

```json
[
  {"op":"view.proofSetup","profile":"coated-cmyk","intent":"relative","bpc":true,"simulatePaper":true},
  {"op":"view.savePreview","path":"proof.png"},
  {"op":"view.proofSetup.colorBlindnessProtanopia"},
  {"op":"view.savePreview","path":"protanopia.png"},
  {"op":"view.proofColors","on":false}
]
```

`view.savePreview` is an OpenShop extension for writing a display PNG.
Ordinary exports ignore proofing and warnings. RGB8 previews assume an
sRGB source and monitor. Built-in targets are `coated-cmyk` (default),
`srgb`, `display-p3`, `adobe-rgb-compat`, `prophoto-compat`, `linear-srgb`,
`rec2020`, `gray-gamma-2.2`, `sgray` and `lab-d50`. Intent can be
`relative`, `perceptual`, `saturation` or `absolute`.

### View > Gamut Warning

Ctrl/Cmd+Shift+Y toggles a gray overlay for the proof gamut. Color Range >
Out of Gamut works even with the warning hidden. The selection and reported
count use a Delta E76 threshold (default 4). The display interpolates
warning flags instead, so edges can differ. Custom ICC files are unsupported.

```json
[
  {"op":"view.gamutWarning","on":true,"threshold":7.5},
  {"op":"select.colorRange","select":"outOfGamut"}
]
```

Each `view.gamutWarning` step prints a JSON report on successful script
completion with the profile, threshold, out-of-gamut pixel count and fraction.

### Marquee selections

Press **M** for a rectangle. Shift+M cycles through ellipse, single row,
single column and rectangle. Choose a mode in the options bar, or hold
Shift to add, Alt to subtract or both to intersect when pressing down.
Use A for ellipse smoothing and [ or ] for feather radius (Shift steps
by 10 px). Drag a box, or click a row or column. Esc cancels the drag.

In Replace mode, drag inside a selection to move just its outline. Arrow
keys nudge it one pixel (Shift: ten). Move the outline back to recover
parts that went outside the canvas. Click
an already selected full row or column in Replace mode to deselect.
Ctrl/Cmd+A selects the canvas, Ctrl/Cmd+D deselects, Ctrl/Cmd+Shift+I
inverts. Selection edits support undo and redo.

```json
[
  {"op":"select.rect","x":20,"y":15,"width":200,"height":125,"ellipse":true,"antiAlias":true,"feather":2.5},
  {"op":"select.rect","x":0,"y":70,"width":256,"height":1,"line":"row","mode":"subtract"},
  {"op":"select.inverse"}
]
```

`select.rect` uses width and height, not inclusive endpoints. For a single
line, supply its actual dimensions as well as `line`. The command reports
`null` on ordinary success or a JSON warning for certain empty or weak
selections. `select.all`, `select.deselect` and `select.inverse` also print
`null` on success. Older `select_rect` and `select_ellipse` commands retain
their inclusive coordinates and hard edges.

### Layer > Warp Pixels

Choose **Warp Pixels...** on an unlocked raster layer or embedded Smart Object. Drag a cyan control
point and release to preview. W switches from Custom to Arc and cycles the
presets. Shift+W goes backwards. Use Up/Down for bend or cylinder wrap,
V for vertical presets and I for nearest or smooth sampling. R restores
the starting grid. Enter applies one undoable edit; Esc cancels.

On a raster layer with a selection, Warp moves the selected pixels and the selection
together. A linked pixel mask follows; an unlinked one stays put.
Unlike Transform Selection, this resamples the layer and **clips the
result to the canvas**. Enlarge the canvas first if you need more room.
For non-destructive edits, convert to a [Smart Object](#embedded-smart-objects)
first. Shapes, groups and vector-masked raster layers are not supported.
For editable type the menu changes to [Warp Text](#editable-type).

Scripts use the same warp styles and meshes described below:

```json
{"op":"edit.transform.warp","style":"flag","bend":45,"interpolation":"bilinear"}
```

Omit `layer` to use the active layer. A `rect` confines the source box.
RGB8 layer Warp uses the same smooth kernel for bilinear and bicubic,
matching PhotoCraft. Transform Selection samples those differently.

### Select > Transform Selection

Transform a selection without changing layer pixels. Drag to move, drag a
corner to scale about its opposite, or Ctrl/Cmd-drag one corner to distort.
Release to preview the new outline. Arrows nudge, [ and ] rotate, Shift
increases the step, X and Y flip. I cycles bilinear, bicubic and nearest.
R resets the frame, Esc cancels and Enter applies one undoable edit.
Every preview samples the original mask, not the previous preview.

```json
[
  {"op":"select.rect","x":40,"y":32,"width":128,"height":96,"ellipse":true},
  {"op":"select.transformSelection","scaleX":120,"scaleY":80,"rotate":15,"reference":"center","interpolation":"bicubic"},
  {"op":"select.transformSelection","quad":[[12,20],[190,12],[205,175],[45,140]]}
]
```

`select.transformSelection` also accepts `dx`, `dy`, `skewX`, `skewY`, a
six-number affine `matrix` ([a,b,c,d,e,f]), or `corners` as an alias for
`quad` (clockwise from top left). Scales are percentages, angles in degrees.
The optional `rect` frame is [left,top,right,bottom]. The pivot can be a
named frame point such as `bottomRight` or an [x,y] pair. Replies report
whether the mask changed and, on change, its full [x,y,width,height] bounds
or null for an empty result. Off-canvas coverage survives successive
transforms and undo/redo, not other mask edits or document reloads.

Press W to cycle through the 15 warp presets, Cylinder, Custom and the
original frame. Shift+W goes backwards, so it opens Custom directly.
Changing style starts again from the original selection. Up/Down adjust
bend (wrap for Cylinder); hold Shift for steps of 10. V toggles vertical
presets. In Custom, drag a control point and release to preview. Press
H, V or C to split the middle patch horizontally, vertically or both.
Splitting adds handles without changing the curve.

Scripts can use `{"op":"select.transformSelection","style":"flag","bend":50}`
with optional `vertical`, `hDistort` and `vDistort`. For `cylinder` supply
`values`: [left,bottom,right,top,top depth,bottom depth,wrap]. A custom
`mesh` has increasing `us` and `vs` knots from 0 to 1, and row-major
`points` in document coordinates. For C by R patches use (3C+1) by
(3R+1) control points, each an [x,y] pair.

### Lasso and Polygonal Lasso

Choose **LS** and drag a freehand outline, or choose **PL** and click
corners. Shift+L switches between the two (L still selects Line). Close a
polygon by clicking its first point or pressing Enter. Backspace removes
the last corner. Esc cancels without changing the selection.

Hold Shift on the first press to add, Alt to subtract, or both to intersect.
Use A to toggle smoothing and [ or ] to adjust feathering before drawing
(Shift changes it by 10 px). Each finished outline is one undo step.

```json
[
  {"op":"select.lasso","points":[[12,16],[150.5,21],[120,180],[22,137]],
   "polygonal":true,"antiAlias":true,"feather":3.25,"clipToCanvas":true},
  {"op":"select.lasso","points":[[60,60],[110,65],[78,117]],"mode":"subtract"}
]
```

Batch mode reports whether a selection remains and warns when no pixel
exceeds 50% coverage. Lasso retains only the canvas portion of the outline,
even when `clipToCanvas` is omitted. Custom history names aren't supported.

### Magic Wand

Press **W** and click the canvas. In the options bar, click the left or
right half of Tol to decrease or increase tolerance, or use `[` and `]`.
Shift changes it by 10. Click the sample size to cycle through Point, 3, 5,
11, 31, 51 and 101 px squares. Averaging weights color by opacity and
keeps the clicked pixel's alpha. If the clicked color falls outside the
average's tolerance, the Wand finds no region.

Turn off Contiguous to match across the image. On an RGB8 raster layer the
Wand compares visible colors regardless of opacity; All layers samples the
composite and compares opacity as well. Click Replace to cycle the selection
mode, or hold Shift to add, Alt to subtract or Shift+Alt to intersect for
one click. Undo restores the previous selection. Batch defaults:

```json
{"op":"select.magicWand","x":30,"y":40,"tolerance":32,"sampleSize":1,
 "contiguous":true,"antiAlias":true,"sampleAllLayers":false,"mode":"replace"}
```

### Select > Grow and Similar

Start with a selection that includes at least one pixel at 50% coverage or
higher. Grow selects matching neighbors connected horizontally or vertically.
Similar also selects disconnected matches. Both use the colors of the
original selection; the tolerance does not drift as new pixels are added.
The result is a hard selection. Use Feather afterwards for a soft edge.

Tab switches between Grow and Similar. B switches between the active layer
and Sample All Layers. Adjust tolerance with the slider or arrows, compare
with Space, then press Enter to apply or Escape to cancel. Tolerance is
0–255 per RGBA channel, default 32. Batch examples:

```json
[
  {"op":"select_rect","x0":15,"y0":20,"x1":32,"y1":36},
  {"op":"select.grow","tolerance":12},
  {"op":"select.similar","tolerance":6,"sampleAllLayers":true}
]
```

### Select > Modify

Make a selection, then choose Expand, Contract, Smooth, Border or Feather
from Select. White is selected; gray is partial coverage. Space compares the
original, Tab switches operations, and arrows change the radius by 1 px
(Shift: 10, Alt: 0.1). The slider updates the preview on release.
Enter applies one undoable change; Escape cancels. An empty result deselects.

By default edge pixels extend beyond the canvas. B toggles Apply at Canvas
Bounds, treating the exterior as unselected. Border always uses the canvas edge.
Batch operations require an active selection. For example:

```json
[
  {"op":"select_rect","x0":0,"y0":20,"x1":180,"y1":160},
  {"op":"select.modify.contract","radius":8,"applyAtCanvasBounds":true},
  {"op":"select.modify.smooth","radius":5},
  {"op":"select.modify.feather","radius":2.5}
]
```

Expand, Contract and Smooth accept 1–500 px (Expand and Contract truncate,
Smooth rounds). Use `select.modify.expand` for Expand and
`select.modify.border` for Border (1–200 px). Feather accepts 0.1–1000 px.

### Layer masks

Use **Layer > Layer Mask** to reveal or hide the whole layer or a selection. **From Transparency** moves raster alpha into an editable mask. Click the mask thumbnail to paint black to hide or white to reveal. Eraser restores coverage. Ctrl/Cmd+I inverts the mask. Click the image thumbnail to edit pixels again.

- Shift-click a mask to disable or enable it. **Apply** bakes even a disabled mask into raster alpha; **Delete** discards the mask without baking it.
- Click between thumbnails to link or unlink. With Move, an unlinked mask can move independently. Drag a mask onto another layer to move it, or Alt/Option-drag to copy it. The destination must be unmasked.
- Selection-based creation consumes the selection. Undo restores it along with the previous layer state.
- **Layer > Layer Mask > Properties** previews Density (0–100%) and Feather (0–1,000 px) without repainting the mask. Tab switches sliders; arrows adjust by 0.1, Shift+arrows by 1. Enter commits one undo step; Esc cancels. **Defaults** restores 100% and 0 px. **Reset Mask** instead fills the mask white and keeps the settings. **Apply Layer Mask** bakes the effective coverage, including feathering.

Example batch commands on the active layer:

```json
[
  {"op":"select_rect","x0":10,"y0":17,"x1":64,"y1":106},
  {"op":"layer.layerMask.revealSelection"},
  {"op":"layer.layerMask.edit","density":80,"feather":3.5},
  {"op":"layer.layerMask.linked","linked":false},
  {"op":"translate","target":"layerMask","x0":12,"y0":0},
  {"op":"layer.layerMask.enabled","enabled":true}
]
```

Use `layer.layerMask.edit` with either or both properties. `layer.layerMask.reset` resets coverage. PSD and layered TIFF store density as a byte and feather as a pixel radius.

Other `layer.layerMask.` operations: `revealAll`, `hideAll`, `hideSelection`, `fromTransparency`, `apply`, `delete`, `moveTo`. Optional `layer` and required `moveTo.to` are numeric layer IDs, not the zero-based indices used by `select_layer`. `copy` and `replace` default to false. Unlike the menu, a scripted creation can replace an existing mask. Omit the boolean on `enabled` or `linked` to toggle. Use `"target":"layerMask"` with `brush`, `fill`, `bucket`, `invert_rgb`, `filter` or `translate`. See [test scope](docs/photocraft-parity.md#layer-masks).

### Knockout

Put a shape above the layers you want to cut through. Set its Fill to zero, then choose **Layer > Blending Options > Knockout**. In a pass-through group, **Shallow** reveals the layers below the group. **Deep** reaches the protected bottom raster, or transparency if none exists. An isolated group confines the operation. Use Opacity to fade the hole, or a layer mask to limit its area. **None** restores ordinary blending.

To keep a Background, lock the bottom raster with the square below its visibility control (batch: `{"op":"set_locked","value":1}` on that layer). On the shape layer:

```json
{"op":"layer.layerStyle.blendingOptions","knockout":"deep","fillOpacity":0,"opacity":60}
```

### Layer Fill and Opacity

Select a layer and use **Layer Fill** and **Layer Opacity** independently. Try Hard Mix with 50% Fill, then compare it with 100% Fill and 50% Opacity. Fill changes how the colours blend; Opacity fades the result. Clear **Transparency Shapes** to treat the layer's own alpha as additional Fill in [the eight affected modes](docs/photocraft-parity.md#layer-fill). A mask still controls coverage.

Batch commands: `{"op":"set_fill_opacity","value":50}`, `{"op":"set_opacity","value":100}`, `{"op":"set_transparency_shapes","value":0}`. Save as PSD or layered TIFF to keep these controls editable.

### Embedded Smart Objects

**Image Size** redraws each placement from the embedded file rather than
stretching its last preview. Straight placements default to bicubic sampling;
perspective placements adjust the filter across the image. The Resample
menu controls raster layers, not the Smart Object's own sampler.
**Canvas Size** moves the existing pixels and placement together. Use
Replace Contents after either operation to change shared instances
without resetting their placement.

With **Move** active, select an embedded Smart Object and choose **Nearest**
for crisp pixel art, **Bilinear** for softer edges, or **Bicubic**. The choice
applies to that instance, even when copies share the same source. A non-flat
warp uses its own mesh sampler. PSD saves the rendered pixels but not this
override: after reopening, select the method again before replacing contents.
Scripts can use `{"op":"layer.smartObjects.setInterpolation","interpolation":"nearest"}`
with an optional `layer` ID or name.

Use **Layer > Reset Transform** or the Move tool's **Reset Transform** button
to restore an embedded Smart Object to the current source's pixel dimensions.
It stays centered on the average of its four corners. This clears rotation,
skew, perspective and warp on that instance, keeping Smart Filters and the
chosen interpolation. Linked masks follow the placement. Reset is one undo
step, or none if the object is already untransformed. Scripts can use
`{"op":"layer.smartObjects.resetTransform"}` with an optional layer ID or name.

**Layer > Warp Pixels...** stores a Smart Object warp separately from the
embedded file. It applies to the entire placement, not just selected pixels.
Open the command again to edit the saved preset or mesh. Backspace previews
removing the warp, R restores the stored settings, Enter commits, and Esc
cancels. Smart Filters run after the warp. Replacing the contents with a
different aspect ratio can turn a preset into an editable mesh to preserve
the warped outline. Only the visible canvas region is shown, but moving the
object renders it again from its source.

Use `layer.smartObjects.warp` in scripts to require a Smart Object, or
`edit.transform.warp` to accept raster, type or Smart Object layers. For example:

```json
{"op":"layer.smartObjects.warp","style":"arc","bend":32,"vertical":true}
```

Use **File > Place Embedded** for PNG, JPEG, supported RGB8 PSD or TIFF. The original file is stored in the document, not a path. **Layer > Convert to Smart** embeds the current unlocked raster as PNG. Use **V** (Move) to drag the object or any corner for perspective. Esc cancels a drag.

- **Layer > Edit Contents** opens an embedded document tab. Ctrl/Cmd+S writes an editable PSD into all instances in the parent, not to the original file. Close the contents tab and save the parent to disk. Ctrl/Cmd+Shift+S in the child saves a separate PSD copy without updating the parent.
- Duplicate via the layer panel to share contents. **Layer > New via Copy** makes an independent source. **Replace Contents** changes all shared instances without resetting their corners. **Export Contents** writes the embedded bytes as-is; use the original extension, or `.psd` after editing contents.
- **Layer > Rasterize Smart** keeps the rendered pixels and discards the source for that instance. Use a new output path and save in PSD or layered TIFF to keep objects editable. See [format limits and verification](docs/photocraft-parity.md#embedded-smart-objects).

Batch example (`quad` uses canvas pixels, clockwise from top left):

```json
{"width":800,"height":600,"commands":[
  {"op":"smart.place","path":"art.png","quad":[20,50,360,30,380,390,40,420]},
  {"op":"smart.duplicate"},
  {"op":"smart.transform","quad":[420,50,780,80,750,420,440,390]},
  {"op":"smart.replace","path":"updated.png"},
  {"op":"save","path":"placements.psd"}
]}
```

Also available: `smart.convert`, `smart.newViaCopy`, `smart.export` (with `path`) and `smart.rasterize`.

### Smart Filters

Apply a supported filter to an unlocked Smart Object. The original stays embedded. Each placement has its own stack, even when copies share the same source. Select a filter under the layer to change its settings, opacity or blend mode in the options bar. Drag to reorder, toggle visibility to compare, or click X to remove. The bottom filter runs first.

The first active selection becomes a shared filter mask if none exists. Click its thumbnail to paint black to hide the effect or white to reveal it. Shift-click to bypass the mask. Save to a new PSD or layered TIFF to retain editability.

Drag a filter name onto another Smart Object layer to move it, or hold
Alt/Option when starting the drag to copy it. Drag the **Smart Filters**
heading for the whole stack. A single filter never brings the mask. A
whole stack brings it only if the destination has none. The destination's
existing filters run first. Undo restores both layers together.

On shorter windows the Filter menu wraps into columns. Average keeps
opacity and fills with the mean color. On raster layers, pixels at least
half selected choose the color; the soft selection fades the result. Blur
uses a five-point kernel and changes coverage. Blur More uses a 3×3
kernel and preserves coverage.

Smart Blur offers Low, Medium and High quality. Choose Normal for
smoothing, Edge Only for white edges on black, or Overlay Edge to
draw edges over the smoothed image. Shift steps the radius or threshold
by 0.1 instead of 1.

Gaussian Blur accepts 0.1–1000 px and Box Blur 1–2000 px. Shape Blur
accepts 5–1000 px. Hold Shift to step by 0.1 px. For Shape Blur, use
the shape control to cycle through circle, ring, square, diamond, triangle,
hexagon, star, heart and cross. Batch commands can instead supply a
portable vector `shapePath`.

Lens Blur accepts 0–100 px. On a Smart Object, use the shape control
for three to eight iris blades. Click either side of **< Curve >** to
cycle through curvature, rotation, depth, focus, invert, brightness,
threshold, noise, distribution, monochrome and seed. Adjust the value
in the next box. For a layer mask or named alpha channel to drive focus,
apply the named command to a raster layer. For example, set
`"depthMap":"channel","depthChannel":"Depth"` for an existing channel.

Tilt-Shift, Iris Blur and Field Blur use 0–500 px blur. On a Smart
Object, choose a setting with the arrows next to the blend mode,
then click the left or right half of its value to adjust it. Tilt-Shift
controls the angle, focus band and transition. Iris controls the
ellipse radii, angle, roundness and feather. For Iris, Field and Spin Blur,
choose **Pin list** to add or delete pins and **Pin** to cycle through
them. New Field pins start sharp. X and Y are fractions of the placed
content by default. Pass `"pinSpace":"canvas"` in a named command
to anchor pins to the canvas instead.

Spin Blur rotates samples within an ellipse. Set the arc (0–360
degrees), then choose the ellipse radii and orientation. Path Blur
uses speed (0–500 px) and taper (0–100%). Select **Paths** or **Points**
and use the adjacent **Delete / Add** control to edit the list.
New points start midway along the selected segment.

For all five Blur Gallery filters, select the Smart Filter row and
click **Edit pins**. Drag a handle to move a pin or path point.
The overlay follows the pointer; releasing applies one undoable edit.
Click a handle to select it without moving it. Esc cancels an unfinished
drag and exits pin editing. **Done editing** hides the overlay.

**Shape, Lens and Blur Gallery exchange:** OpenShop retains editable settings in an
OpenShop-specific PSD or layered TIFF field. PhotoCraft displays the
cached image but cannot reapply this stage after an edit. Its PSD writer
omits the settings. Keep the OpenShop file if you need to edit the effect.

**Filter Gallery:** Click the effect name for the picker or use the arrows
to cycle through effects. Use Add to stack effects, Prev/Next to select one, Earlier/Later to
change the order, and Hide/Show to compare. FG/BG sets the ink and paper
colors for dot, circle and line patterns. Preview the stack, then apply it
as one undoable edit. On a Smart Object, choose Edit stack to reopen it.
Use the arrows beside the page number to browse the picker. The gallery
covers all 14 Sketch effects, all three Distort effects (Diffuse Glow,
Glass and Ocean Ripple), all six Texture effects, all eight Brush
Strokes effects, Glowing Edges and all 15 Artistic effects (47 total).
Cutout traces the whole reference area before rendering individual tiles.
Adjust Levels, Simplicity and Fidelity to control the color regions and
the shape of their boundaries. In Neon Glow, choose FG or BG beside the
Glow swatch to copy a color, or Reset to restore the default blue.
Use the left arrow to decrease Size below zero and light the shadows.
Texture includes Craquelure, Grain, Mosaic Tiles, Patchwork, Stained
Glass and Texturizer. Grain has ten modes, from regular to speckle.
Chrome and Halftone Pattern can use standard editable PSD descriptors.
Other stacks marked **Private PSD settings** remain editable in OpenShop,
but other editors may only show the cached result.

A batch can list the available effects with `{"op":"filter.filterGallery","list":true}`.
For example, this applies Chrome first and prints the result in blue rings:

```json
{"op":"filter.filterGallery","foreground":"#2155ec","effects":[
  {"filter":"chrome","params":{"detail":4,"smoothness":7}},
  {"filter":"halftonePattern","params":{"size":4,"contrast":12,"patternType":"circle"}}
]}
```

**Last Filter:** Choose Filter > Last Filter or press Ctrl+Alt+F
(Cmd+Option+F on macOS) to apply the last committed filter again on
the current raster layer or Smart Object. The current selection applies.
Undo and cancelling a dialog do not replace the remembered settings.
For example, follow `{"op":"filter.blur.gaussianBlur","radius":2.25}`
with `{"op":"filter.lastFilter"}` in the same batch. To redirect the
repeat, supply a layer ID on the repeat command.

**Color to Alpha:** Use FG or Use BG to pick the color to remove, or enter
RGB values. Clear and Opaque set the transparency and opacity thresholds.
The filter removes the key color from partially transparent edges. Applying
it to a locked Background converts it to Layer 0; Undo restores the lock.
Editable settings in PSD and layered TIFF are private to OpenShop.

**Reduce Noise:** Strength sets luminance smoothing from 0 to 10. Increase
Preserve to keep fine detail, Color to smooth color noise, or Sharpen to
restore contrast. JPEG fix softens compression blocks without moving the
block grid when you select part of a layer. OpenShop keeps these Smart
Filter settings privately in PSD and layered TIFF.

**Lighting Effects:** Use Light to select Spot, Point or Infinite and adjust
the selected lamp. Aim controls spot targets, cone and hotspot, or the angle
and elevation of an infinite light. Color sets the lamp RGB and the surface
gloss, metallic highlights and exposure. Relief uses a color channel, alpha
or luminance for the surface texture. Add and Delete change the light list;
Prev and Next select a lamp. Negative intensity darkens. OpenShop retains
the editable settings privately in PSD and layered TIFF.

**Relight:** Filter > Relight estimates the current shading and replaces it
with a directional light. Angle 0 lights from the right and 90 from above.
Elevation lifts the light toward the viewer. Set the direct intensity,
ambient light, warmth and softness, or set intensity to zero for the original.
OpenShop saves editable Smart Filter settings privately in PSD and layered
TIFF. Other editors may show only the cached result.

**Lens Flare:** Choose Filter > Lens Flare and use the arrow keys on Lens
to cycle through Zoom, 35 mm Prime, 105 mm Prime and Movie Prime. Set
brightness from 10 to 300%. The center coordinates are percentages:
50, 50 is the middle of the frame. On a selected raster layer the frame
is the selection, not the full canvas. Negative values move the flare
outside the frame.

**Render filters:** Choose Clouds, Difference Clouds or Fibers to preview
a texture on the active layer. Use current FG / BG to pick up the editor
colors, or New seed to try a different pattern. Fibers also has Variance
and Strength controls. A selection limits the edit without shifting the
pattern. On Smart Objects, reopen the filter to adjust the saved texture.

**Stylize filters:** Choose Filter > Emboss to set the light angle
(−180° to 180°), height (1–100 px) and amount (1–500%). Trace Contour
draws a one-pixel line in each channel where neighbors cross the selected
level (0–255). Choose Lower for the brighter side or Upper for the darker
side. In RGB8, Upper also marks pure white next to darker pixels. Transparent
neighbors do not count. A selection limits writes but does not hide
neighbors outside its boundary.

Diffuse offers Normal, Darken Only, Lighten Only and Anisotropic modes.
Wind offers Wind, Blast and Stagger from either direction. Stagger rotates
runs within each selected row. Both filters accept seeds from 0 to
4294967295. PSD and layered TIFF preserve the cached result, but the
standard descriptors omit the seed, so re-rendering uses seed 0.

Tiles divides the shorter side of the selection or image into 1–99 tiles.
Set Offset to 1–99% of a tile and choose background, foreground, inverse
or unaltered for the gaps. New filters use the current swatches. When
editing a Smart Filter, click **Use current FG / BG** to replace its stored
colors. PSD stores RGB colors and a rounded offset but not the seed or
swatch alpha.

Extrude creates blocks or pyramids. Set size (2–255 px), depth (1–255)
and either random or color-based height. Solid front replaces the shifted
texture of block faces with each cell’s average color. Mask partial skips
incomplete cells at the edge. PSD preserves these choices, rounds size and
depth, and resets the random seed to zero when re-rendered.

Oil Paint follows local edges to smooth RGB color without changing layer
coverage. Set Stylization and Scale (0.1–10), Cleanliness, Bristles and
Shine (0–10), and Lighting and its angle (−180° to 180°). Type a decimal
or use arrows for tenths, Shift+arrow for whole units. With lighting off
or zero shine, the filter skips bristle lighting. OpenShop retains editable
settings in a private PSD/layered TIFF entry. PhotoCraft’s pinned PSD writer
omits this filter; other editors may show only the cached result.

Tab moves between fields, arrows adjust, Space toggles preview, Enter
applies and Esc cancels. On a Smart Object, click Edit relief or Edit
contour to revise a stage. Find Edges and Solarize apply immediately.
Solarize inverts channel values above 127 in RGB8.

```json
[
  {"op":"filter.stylize.emboss","angle":135,"height":3,"amount":100},
  {"op":"filter.stylize.findEdges"},
  {"op":"filter.stylize.solarize"},
  {"op":"filter.stylize.traceContour","level":128,"edge":"upper"}
]
```

All four use standard PSD Smart Filters. Fractional Emboss and Trace
Contour parameters run at their live precision but are rounded to whole
numbers when written to PSD.

**Pixelate filters:** Choose Filter > Mosaic for square cells (2–200 px,
default 10). This replaces the old Pixelate command at numeric ID 9.
It averages coverage as well as color. Color Halftone screens the RGB
channels at independent angles with a maximum radius of 4–127 px.
The fourth angle is stored but does not affect RGB. A raster selection
sets the grid origin. Type a value or use the arrows, Tab to switch
fields, Space to toggle preview, Enter to apply and Esc to cancel.
On a Smart Object, click Edit cells or Edit screen to change a stage.
Facet and Fragment apply immediately without settings.

```json
[
  {"op":"filter.pixelate.mosaic","cellSize":6},
  {"op":"filter.pixelate.fragment"},
  {"op":"filter.pixelate.facet"},
  {"op":"filter.pixelate.colorHalftone","maxRadius":8,"channel1":108,"channel2":162,"channel3":90,"channel4":45}
]
```

All four use standard PSD Smart Filter descriptors. Color Halftone
angles are rounded to integers and clamped to ±360° when saved, and
the radius is stored as a whole number. Use integer settings in those
ranges to preserve the live appearance after a Smart Object re-render.

**Seeded Pixelate filters:** Crystallize fills each cell with a sampled
color. Pointillize paints dots over a background that starts with the
desktop background swatch. Both take a cell size of 3–300 px. Crystallize
remembers the last applied size in the document. Mezzotint has ten
patterns: fine, medium, grainy or coarse dots, and short, medium or
long lines or strokes. Click the pattern arrows to cycle through them.
Enter a Seed (0–4294967295) to repeat a pattern. Use Edit cells or Edit
pattern on a Smart Object to change it without adding another stage.

```json
[
  {"op":"filter.pixelate.crystallize","cellSize":9,"seed":23},
  {"op":"filter.pixelate.mezzotint","type":"grainyDots","seed":42},
  {"op":"filter.pixelate.pointillize","cellSize":5,"background":"#fff1de","seed":37}
]
```

**Saving:** As in PhotoCraft, the standard PSD Smart Filter descriptors
for these three effects do not store the seed. The saved preview keeps
the result, but re-rendering a reopened Smart Object uses seed 0. Use
seed 0 for repeatable edits across saves, or retain the batch steps.
Pointillize stores a whole cell size and opaque RGB background in PSD.

**Video filters:** Choose Filter > De-Interlace to remove odd or even
fields. Interpolation reconstructs lines from adjacent retained fields;
Duplication copies a neighboring line instead. Numbering starts at 1
at the top of the raster selection or, without one, at the top of
the canvas. Use Tab to switch rows, arrows to change options, Space
to preview, Enter to apply or Esc to cancel. For a Smart Object, use
Edit fields to revisit the settings. Filter > NTSC Colors immediately
darkens highly saturated colors that exceed the signal chroma limit.

```json
[
  {"op":"filter.video.deInterlace","eliminate":"oddFields","createBy":"interpolation"},
  {"op":"filter.video.ntscColors"}
]
```

Use `evenFields` and `duplication` for the other options. NTSC Colors
uses a standard PSD Smart Filter. De-Interlace uses private settings;
other editors may show only its cached appearance.

**Custom and HSB/HSL:** Choose Filter > Custom, click a cell in the
5×5 grid and type its weight (−999 to 999). Set Scale (1–9999) and
Offset (−9999 to 9999). Tab moves between fields. Arrows adjust by one;
Shift+arrow adjusts by a tenth. The center starts at 1. For a simple
sharpen, set it to 5 and its four immediate neighbors to −1.

Filter > HSB/HSL reinterprets RGB channels as hue, saturation and
brightness or lightness, or converts them back. Choose Input and Row
order with the arrows. Use the full RGB layer, not a mask or a single
channel. In either dialog, Space toggles preview, Enter applies and Esc
cancels. On a Smart Object, select the filter and click Edit matrix or
Edit HSB/HSL to change it without adding another stage.

Sample batch steps (apply the conversions separately from the sharpen):

```json
[
  {"op":"filter.other.custom","kernel":[0,0,0,0,0,0,0,-1,0,0,0,-1,5,-1,0,0,0,-1,0,0,0,0,0,0,0],"scale":1,"offset":0},
  {"op":"filter.other.hsbHsl","inputMode":"rgb","rowOrder":"hsl"}
]
```

Integer Custom settings use a standard PSD Smart Filter descriptor.
Fractional Custom and HSB/HSL settings stay editable in OpenShop via
private metadata. Other editors may show only the saved appearance.

**Minimum, Maximum and Offset:** On a raster layer, type the radius or
signed pixel offsets into the preview panel. Tab switches offset axes.
Use Left/Right for the mode and Up/Down to change a value. Hold Shift
for tenths of a pixel on radius or steps of ten on offsets. Space toggles
preview, Enter applies one undoable edit and Esc cancels. On a Smart
Object, adjust the corresponding controls on the Smart Filter row's
options bar.

Minimum spreads dark and opaque pixels; Maximum spreads light and
transparent pixels. Both ignore hidden RGB. Squareness rounds the radius
to the nearest pixel, Roundness drops its fractional part. Offset uses
Wrap, Repeat edge or Transparent outside the canvas. A selection limits
the result, not the area sampled. Offset and square extrema use standard
PSD settings. Roundness remains editable in OpenShop via a private PSD
or layered TIFF field that PhotoCraft does not reapply.

**Noise and sharpening:** Median uses a disc; Dust & Scratches uses
a square. Both accept radii up to 500 px. Dust & Scratches changes RGB
together if any channel exceeds the threshold, and tests alpha separately.
On a raster, any nonzero selection coverage enables the full Dust edit.
Despeckle and Sharpen Edges are fixed presets.

Add Noise defaults to 12.5% uniform color noise. Select its Smart Filter
row to change distribution, amount, Mono/Color or seed. Shift-click
the amount to change it in tenths. Use seeds up to 2147483647 for
reproducibility after PSD or layered TIFF reload: larger unsigned seeds
work live but saturate on export, matching PhotoCraft.

**Distortions:** On a Smart Object, use the options bar for Twirl's
angle, Pinch strength, Spherize axis, Polar Coordinates direction or
Ripple size. For Wave, choose a generator count and shape. Cycle the
parameter selector through edge behavior, wavelength limits, amplitude
limits and seed, then adjust the adjacent value. Click the left or
right half to decrease or increase a setting. Shift gives tenths for
continuous controls. Wave renders at most 64 generators.

ZigZag lets you adjust the signed
amount, ridges and style. For Shear, click **Edit curve** and drag a
handle. Use **− Point +** to remove the selected point or insert one.
**Reset curve** restores the amount-based bend. Shear settings use
OpenShop's private PSD/TIFF field; ZigZag uses the standard PSD settings.

For Displace, enter the path to an RGB8 map and press Enter. Red controls
horizontal displacement and green controls vertical displacement. At
100%, level 128 is stationary and each level moves sampling by one pixel.
A Smart Object embeds the two planes, so moving or editing the file does
not update it. Use **Change map** to replace it. Choose Tile or Stretch
and Wrap or Repeat edge. Scripts can use `"mapDocument":0` for a snapshot
of the active document instead of `mapPath`. The PSD format rounds
ZigZag and Displace numeric settings to integers.

Radial Blur offers Spin and Zoom. Choose Draft, Good or Best sampling.
Use X and Y to move the center in 5% steps (Shift: 1%). Amount also
steps by 5 or 1. Surface Blur smooths each color channel independently;
lower its threshold to protect stronger edges.

For Motion Blur, Surface Blur, High Pass, Smart Sharpen and Unsharp Mask, hold Shift when changing
distance or radius to step by 0.1 px. Unsharp Mask also has a threshold
control. Smart Sharpen uses Gaussian blur removal. Its NR control reduces
sharpening of low-contrast detail (0–100%; Shift steps by 0.1%).
The following commands work on raster layers or Smart Objects;
the last command edits the top filter and requires a Smart Object.

```json
[
  {"op":"filter.other.minimum","radius":2,"preserve":"roundness"},
  {"op":"filter.other.maximum","radius":1.5,"preserve":"squareness"},
  {"op":"filter.other.offset","horizontal":-24,"vertical":8,"undefinedAreas":"wrap"},
  {"op":"filter.noise.addNoise","distribution":"gaussian","amount":5.5,"monochromatic":true,"seed":99},
  {"op":"filter.noise.median","radius":6},
  {"op":"filter.noise.dustAndScratches","radius":2,"threshold":30},
  {"op":"filter.noise.despeckle"},
  {"op":"filter.sharpen.sharpenEdges"},
  {"op":"filter.distort.twirl","angle":-90},
  {"op":"filter.distort.pinch","amount":25},
  {"op":"filter.distort.spherize","mode":"horizontalOnly","amount":-50},
  {"op":"filter.distort.polarCoordinates","mode":"polarToRectangular"},
  {"op":"filter.distort.ripple","amount":85,"size":"small"},
  {"op":"filter.distort.wave","generators":3,"type":"triangle","seed":42},
  {"op":"filter.distort.shear","points":[[0,0],[0.5,0.35],[1,0]],"undefinedAreas":"wrap"},
  {"op":"filter.distort.zigZag","amount":-30,"ridges":6,"style":"aroundCenter"},
  {"op":"filter.distort.displace","mapDocument":0,"horizontal":5,"vertical":-10,"fit":"stretch"},
  {"op":"filter.blur.gaussianBlur","radius":0.5},
  {"op":"filter.blur.boxBlur","radius":65},
  {"op":"filter.blurGallery.tiltShift","blur":12,"angle":-20,"focus":0.12,"transition":0.25},
  {"op":"filter.blurGallery.irisBlur","radiusX":0.3,"radiusY":0.45,"feather":0.6},
  {"op":"filter.blurGallery.spinBlur","radiusX":0.4,"radiusY":0.25,"angle":20,"blurAngle":120},
  {"op":"filter.blurGallery.pathBlur","paths":[{"points":[[0.1,0.5],[0.4,0.3],[0.8,0.6]],"speed":30,"taper":45}]},
  {"op":"filter.blurGallery.fieldBlur","pins":[{"x":0.2,"y":0.4,"blur":0},{"x":0.8,"y":0.5,"blur":16}]},
  {"op":"filter.blur.lensBlur","radius":12.5,"shape":"pentagon","bladeCurvature":25,"depthMap":"transparency","focalDistance":128},
  {"op":"filter.blur.shapeBlur","radius":12.5,"shape":"star"},
  {"op":"filter.blur.shapeBlur","radius":8,"shapePath":{"subpaths":[{"knots":[[0,0],[7,1],[4,8]]}]}},
  {"op":"filter.blur.radialBlur","method":"zoom","quality":"best","amount":15,"centerX":0.4,"centerY":0.6},
  {"op":"filter.blur.surfaceBlur","radius":4.5,"threshold":18},
  {"op":"filter.blur.motionBlur","distance":15.5,"angle":-30},
  {"op":"filter.blur.smartBlur","radius":3.5,"threshold":25,"quality":"high","mode":"overlayEdge"},
  {"op":"filter.sharpen.sharpen"},
  {"op":"filter.sharpen.sharpenMore"},
  {"op":"filter.sharpen.smartSharpen","amount":175,"radius":2.5,"reduceNoise":35},
  {"op":"filter.other.highPass","radius":2.5},
  {"op":"filter.sharpen.unsharpMask","amount":125,"radius":1.5,"threshold":8},
  {"op":"layer.smartFilter.setParams","params":{"threshold":12}}
]
```

Fixed blur commands take no filter parameters: `filter.blur.average`,
`filter.blur.blur` and `filter.blur.blurMore`.

Example batch commands after `smart.place`:

```json
[
  {"op":"filter","value":3,"radius":3},
  {"op":"layer.smartFilter.setParams","index":0,"fx_radius":5,"opacity":70},
  {"op":"brush","target":"filterMask","x0":12,"y0":20,"x1":40,"y1":20,"radius":4,"color":4278190080}
]
```

Indices start at zero in processing order. Other `layer.smartFilter.` operations: `move` (index, to), `delete` (index), `visibility` (index, value), `stack` and `maskEnabled` (value 0/1), `maskFill` (value 0–255), and `clear`. Use `setParams` with applicable `fx_radius`, `fx_amount`, `angle`, `opacity` or numeric `blend`. The `filterMask` target also accepts `fill` and `filter`. See [supported filters and limitations](docs/photocraft-parity.md#smart-filters).

PhotoCraft-style commands accept a layer ID or name, defaulting to the
active layer. For single-filter edits an omitted index means the top filter.
`blendingOptions` accepts a mode name and opacity as a fraction or percentage
(1 means 100%). Use `setVisible`, `disableSmartFilters`, `disableFilterMask`,
`deleteFilterMask` and `clearSmartFilters` for visibility and removal.
`transfer` requires two distinct layer IDs. Use `filter` (not `index`) to
transfer one filter; omit it for the whole stack.

```json
[
  {"op":"layer.smartFilter.blendingOptions","layer":1,"blend":"screen","opacity":0.625},
  {"op":"layer.smartFilter.transfer","from":1,"to":2,"filter":0,"copy":true}
]
```

### Channels

Choose **View > Channels** to work with RGB components, alpha and spot
planes. Click a label to target it or its left square to toggle visibility.
Choose **RGB** to return to composite editing.

- Click **R**, **G** or **B** to isolate a component. Shift-click another
  to combine them. With this panel open, Ctrl/Cmd+2 selects RGB, +3 to
  +5 select Red through Blue, and +6 to +9 select the first four extras.
  Hold Shift with a component shortcut to toggle it.
- Brush, Eraser and solid fills edit targeted components on the active
  raster. On a single component the brush uses grayscale, but a fill uses
  that component of the fill color. Alpha or spot targets edit their own
  planes without painting RGB. Ctrl/Cmd-click a component to load its
  merged values as a selection, or use **Copy** to save an alpha copy.

- **Save** creates a channel from the selection. **Store** writes it to
  the target. **Load** or Ctrl/Cmd-click restores a selection; **Inv**
  loads its inverse. Hold Shift to add, Alt to subtract, or both to
  intersect when loading or storing.
- **Kind** cycles masked areas, selected areas and spot ink. **Set FG**
  uses the foreground display color. **Copy** duplicates the channel;
  Alt-click to invert the copy. **Name** accepts Enter or Escape.
- In scripts, use `channel.list` to inspect names and zero-based indices.
  For example, after making a selection:

```json
[
  {"op":"select.saveSelection","name":"Sky"},
  {"op":"channel.duplicate","channel":"Sky","name":"Ground","invert":true},
  {"op":"select.loadSelection","channel":"Ground"}
]
```

On a visible RGB raster layer, Alt/Option+Backspace fills with the foreground
and Ctrl/Cmd+Backspace fills with the background. With all RGB channels
active, Fill paints into transparent pixels unless transparency is locked.
Selecting individual components leaves the pixel alpha unchanged.

Press **Shift+F5** or **Shift+Backspace** for Fill on an editable RGB
raster. Click the controls or use Tab to cycle foreground, background,
black, gray and white. Left/Right changes the mode; Up/Down adjusts
opacity by 1% (Shift for 10%). P toggles Preserve Transparency. Enter
applies one undoable edit and Esc closes without painting.
Behind paints underneath existing pixels; Clear reduces alpha. Neither
can change locked transparency. For example, to fill only the existing
coverage of a layer in a script:

```json
{"op":"edit.fill","color":"#176bca","mode":"softLight","opacity":65,"preserveTransparency":true}
```

For an RGB raster, choose the **Round** tip and press **B** for Brush
or **E** for Eraser. Use Alt/Option+[ and Alt/Option+] to cycle the
Brush mode shown above the canvas. Esc cancels an in-progress drag.
Behind and Clear need unlocked transparency. Square and Diamond use the
original drawing tools. In scripts, stroke opacity and flow run from
0 to 1, unlike Fill's percentage. Set a seed for repeatable dithering:

```json
{"op":"paint.stroke","target":"pixels","points":[[1,2],[32,39],[71,11]],"size":19,"hardness":0.33,"opacity":0.73,"flow":0.65,"seed":712,"color":"#c95126","mode":"multiply"}
```

Choose **J** (Healing Brush) on an RGB layer. **Alt/Option-click** to
sample texture from the same document or another open RGB tab. Drag
over the area to repair. The sampled texture appears during the drag;
on release, its lighting and color adapt to the surrounding pixels.
Esc cancels the stroke. **Replace** copies the texture without blending
it into the surroundings.

Healing starts with **Aligned** off. Turn it on to keep the offset for
subsequent strokes. Click **Sampled** in the options bar to cycle
through patterns instead. Pattern strokes apply on release and do not
change the sampled source. For example, in a batch:

```json
{"op":"paint.healingBrush","points":[[75,40],[92,51]],"source":[30,22],"size":23,"hardness":70}
{"op":"paint.healingBrush","points":[[105,55]],"sourceMode":"pattern","pattern":"Bricks","size":33}
```

Choose **S** (Clone Stamp) on an RGB layer. **Alt/Option-click** a
source, then drag to paint from it, including into another open RGB
document. The crosshair tracks the source during same-document drags.
**Aligned** keeps the displacement after release. Turn it off to restart
each stroke at the sampled point. Esc cancels without pairing a source.

Click **Clone 1/5** to cycle through five source slots (Shift-click goes
backward). Choose Current Layer, Current + Below or All Layers. The
options bar also controls blend mode, horizontal flip, rotation and scale.
The script accepts percentages for hardness, opacity, flow and spacing:

```json
{"op":"paint.cloneStamp","source":[20,35],"points":[[65,40],[110,40]],"size":19,"hardness":65,"opacity":80}
```

For repeated strokes, use `cloneSource.set` with a zero-based `index`
and `source`, then omit both `source` and `offset` on `paint.cloneStamp`.
Use `cloneSource.list` to inspect pairings.

Choose **SM** (Smudge) to drag color across an edge. **Finger Painting**
loads the foreground color at the start of the stroke. At 100% Strength,
hold Alt (Option on Mac) when pressing to reverse that setting for just
one stroke. **All Layers** samples the visible raster stack. **Pressure
Size** uses touch pressure to change the tip diameter. Switch **Spacing**
from Distance to Speed for wider gaps during fast drags.

In scripts, set the foreground before a Finger Painting stroke:

```json
[
  {"op":"tools.setColors","foreground":"#00a000"},
  {"op":"paint.smudge","points":[[18,24],[71,31]],"size":23,"strength":83,"fingerPainting":true}
]
```

Choose **BL** (Blur) to soften edges or **SH** (Sharpen) to increase
contrast along them. Use **[** and **]** for size. Click the mode to
cycle through seven blends, or adjust Strength with minus and plus
(Shift changes it by ten). **All Layers** samples visible raster layers
but paints only the active layer. Sharpen defaults to **Protect Detail**.
Press Esc to cancel a preview.

```json
{"op":"paint.sharpen","points":[[12,20],[65,38]],"size":17,"mode":"luminosity","strength":40,"protectDetail":true,"sampleAllLayers":true}
```

Choose **DG** (Dodge) to lighten or **BN** (Burn) to darken. Click the
range to cycle Midtones, Highlights and Shadows. Adjust Exposure with
the minus and plus sides of its control. Protect Tones is on by default.
Turn on **Airbrush** to keep applying exposure while holding still.
Adjust **Rate** in Hz to change how often it builds up.
Hold Alt (Option on Mac) when you start a stroke to swap tools for that
stroke. Esc cancels the preview. The script takes exposure, hardness,
spacing, opacity, flow and smoothing as percentages:

```json
{"op":"paint.dodge","points":[[12,20],[65,38]],"size":17,"range":"shadows","exposure":35,"protectTones":true}
```

Choose **SP** on the left toolbar for Sponge. Click or drag to reduce
saturation. Click **Desaturate** to switch to Saturate, or toggle
**Vibrance** to change how strongly the tool affects muted colors.
Use the minus and plus sides of Flow and Spacing to adjust them;
hold Shift for steps of ten. **Esc** cancels the preview. Unlike
Brush, Sponge script parameters use percentages for hardness, opacity,
flow, spacing and smoothing. Size is the tip diameter in pixels.

```json
{"op":"paint.sponge","mode":"saturate","vibrance":true,"points":[[12,20],[65,38]],"size":17,"flow":50,"hardness":75,"spacing":10,"opacity":100}
```

Press **Alt+Shift+B** (Option+Shift+B on Mac) for Color Replacement.
Choose a foreground color and drag over a raster layer in RGB8, Lab8
or CMYK8. The rightmost button cycles Color, Luminosity, Hue and
Saturation. Choose Once to keep sampling the starting color, or
Continuous to follow the cursor. Find edges limits the stroke at color
steps. Turn off Anti-alias for a hard edge. **Esc** cancels; **B**
returns to Brush. Script tolerance is a percent; opacity is 0 to 1.

```json
{"op":"paint.colorReplacement","points":[[13,9],[24,23],[58,33]],"size":19,"color":"#358ec1","mode":"color","sampling":"once","limits":"findEdges","tolerance":30,"antiAlias":true}
```

Press **Alt+Shift+E** (Option+Shift+E on Mac) for Background Eraser.
Drag across the color you want to remove. Choose Continuous to sample
under the cursor, Once to keep the starting color, or BG swatch to use
the background color. Contiguous stops at barriers, Discontiguous can
cross gaps, and Find edges reduces removal beyond sharp transitions.
The options bar also controls tolerance, pressure and foreground
protection. **Esc** cancels the current stroke.

```json
{"op":"paint.backgroundEraser","points":[[13,9],[24,23],[58,33]],"size":19,"hardness":0.75,"sampling":"once","limits":"findEdges","tolerance":50,"protectForegroundColor":true}
```

Press **Alt+E** (Option+E on Mac) for Magic Eraser on RGB8, Gray8,
single-raster Lab8 and CMYK8 documents. Click
to erase similar colors. Turn off Contiguous to include disconnected
matches, or enable All layers to sample the composite while changing
only the active layer. A selected color channel blends toward the
background color instead of changing transparency. Use **[** and **]**
for tolerance. Shift changes
tolerance and opacity in steps of ten. Script opacity is a percent:

```json
{"op":"paint.magicEraser","x":24.9,"y":20.1,"tolerance":32,"opacity":75,"contiguous":true,"antiAlias":true,"sampleAllLayers":false}
```

Press **Shift+E** for Block Eraser, or **E** for the ordinary Eraser.
The block is 16 screen pixels wide. Zoom in for finer edits. It ignores
brush size, opacity, pressure and texture, but respects selection edges.
On a layer mask it reveals rather than removing layer pixels. The script
equivalent uses `zoom` as a ratio (1 means 100%):

```json
{"op":"paint.pencil","block":true,"erase":true,"zoom":1,"points":[[33,24],[52.5,37.25]]}
```

Press **Shift+B** for Pencil on an RGB8, Gray8, Lab8 or CMYK8 raster.
It starts at one pixel. Use **[** and **]** to change the diameter by one
pixel, or hold Shift to step by ten. **Alt/Option+A** toggles Auto Erase:
starting on a nontransparent foreground pixel paints with the background
color for the entire stroke. Otherwise it uses the foreground. **B** returns
to Brush. In scripts, `autoEraseBackground` can force the choice for a replay.

```json
{"op":"paint.pencil","points":[[6.3,7.1],[18.6,13],[21,34.7]],"size":1,"color":"#2867a3","autoErase":true}
```

With a Round RGB Brush or Eraser, **Alt/Option+P** cycles touch pressure
through Size, Opacity, both and Off. This requires a device and SDL backend
that report touch pressure. Mouse events keep full pressure. In scripts,
enable either control in `brush` and supply pressure from 0 to 1 as the
third coordinate or the `pressure` field. Omitted pressure defaults to 1.

```json
{"op":"paint.stroke","brush":{"pressureSize":true,"pressureOpacity":true},"size":21,"color":"#176bca","seed":7,"points":[[5,45,0.8],[27,12,0.31],[42,40,0.9],[70,4,0.1]]}
```

**Alt/Option+N** cycles the Round RGB Brush or Eraser through Paper,
Canvas, Dots, Wash, Noise and Off. The texture stays fixed to the canvas.
Scripts can apply it once per stroke (default) or to each dab. This
example varies depth with pressure and adds a separate seeded grain:

```json
{"op":"paint.stroke","size":21,"hardness":0.4,"seed":7,"color":"#176bca","points":[[6,11,0.36],[69,45,0.92]],"brush":{"noise":true,"texture":{"enabled":true,"pattern":{"procedural":{"style":"canvas","size":128,"seed":1}},"eachTip":true,"depthJitter":{"control":"penPressure","minimum":0.14}}}}
```

**Alt/Option+J** cycles through Pressure Flow, Size Fade, Opacity Fade,
Size + Flow Jitter and Off. Pressure Flow controls how quickly overlapping
dabs build up. Opacity sets the ceiling. The two fade presets last 64
spacing steps. Turn off the corresponding Alt/Option+P pressure control
to use a size or opacity fade without overriding it.

Scripts can set separate response curves for diameter, flow, opacity and
per-tip texture depth. Here the brush tapers while pressure controls flow:

```json
{"op":"paint.stroke","size":19,"spacing":0.24,"seed":37,"points":[[8,12,0.19],[23,39,0.72],[45,8,0.95],[69,34,0.25]],"brush":{"shapeDynamics":{"enabled":true,"size":{"control":"fade","fadeSteps":24}},"transfer":{"enabled":true,"flow":{"control":"penPressure","minimum":0.1,"curve":[[0,0],[0.4,0.15],[1,1]]}}}}
```

**Alt/Option+S** opens Scattering for the Round RGB Brush or Eraser.
Turn scattering on and choose perpendicular spread or both axes, then
adjust spread (100% is one tip radius), count (1–16 dabs per step) and
count jitter. Spread and count can follow pressure or fade over 64 steps.
The sample strip uses a fixed tip and simulated pressure. Click the arrows
or use Up/Down to select a setting and Left/Right to change it. Shift
makes larger changes. Enter applies the settings; Esc discards them.

```json
{"op":"paint.stroke","size":19,"spacing":0.24,"seed":37,"color":"#348acd","points":[[8,12,0.19],[23,39,0.72],[45,8,0.95],[69,34,0.25]],"brush":{"scattering":{"enabled":true,"bothAxes":true,"count":3,"scatter":{"jitter":2.5},"countJitter":{"jitter":0.35,"control":"penPressure"}}}}
```

**Alt/Option+C** opens Color Dynamics for the Round Brush. Choose Per tip
for a changing color along the stroke, or Per stroke to pick a single
variation. Adjust foreground/background mixing, hue, saturation,
brightness and purity with the arrows. Pressure or a 64-step fade can
drive the foreground/background mix. The preview uses the current
swatches on a neutral RGB strip; actual strokes mix in the document's
RGB, Gray, Lab or CMYK channels. Enter applies, Esc cancels.

```json
{"op":"paint.stroke","size":19,"seed":37,"color":"#348acd","points":[[8,12,0.19],[23,39,0.72],[45,8,0.95],[69,34,0.25]],"brush":{"colorDynamics":{"enabled":true,"perTip":true,"fgBg":{"jitter":0.25,"control":"penPressure"},"hueJitter":0.35,"saturationJitter":0.15,"brightnessJitter":0.1,"purity":0.2}}}
```

**Alt/Option+W** toggles Wet Edges on the Round Brush and Eraser. The
effect follows the rim of the whole stroke rather than outlining each
dab. **Alt/Option+D** opens Dual Brush. Change Mode from Off to combine
the primary stroke with a second tip. Use the arrows to adjust diameter
relative to the primary tip, hardness, roundness, angle, spacing, scatter,
count, direction and flip. Enter applies the previewed settings; Esc
discards them. These controls work on RGB, Gray, Lab and CMYK rasters.

Scripts can specify both diameters together under `brush`. A top-level
`size` then scales both tips, keeping their ratio.

```json
{"op":"paint.stroke","seed":37,"color":"#348acd","points":[[8,12],[23,39],[45,8],[69,34]],"brush":{"size":24,"wetEdges":true,"dualBrush":{"enabled":true,"mode":"multiply","size":14,"roundness":0.45,"angle":33,"hardness":0.5,"spacing":0.57,"scatter":0.68,"bothAxes":true,"count":2}}}
```

**Alt/Option+R** opens Brush Tip for the Round Brush and Eraser. Lower
Roundness to make a flat nib. Set Angle for a fixed slant or choose
Direction to follow the stroke as it turns. Initial direction holds the
first slant instead. Angle and roundness also respond to pen pressure,
fade and jitter. Flip X and Y can mirror a sampled tip or vary per dab.
The preview updates as you adjust the settings. Enter applies; Esc cancels.

```json
{"op":"paint.stroke","size":32,"hardness":1,"seed":37,"points":[[12,14,0.2],[52,41,1],[96,12,0.6]],"brush":{"angle":30,"roundness":0.45,"shapeDynamics":{"enabled":true,"angle":{"control":"direction"},"roundness":{"control":"penPressure","minimum":0.3}}}}
```

**Alt/Option+U** opens Brush Pose. Enable it to supply tilt, rotation
and pressure for the mouse. Use the override switches to replace pen
readings instead. Tilt Scale stretches the tip vertically before rotation;
Brush Projection lengthens a round tip along the lean and foreshortens a
flat or sampled tip. For pressure to change diameter or opacity, select
that control with **Alt/Option+P**. The Brush Tip panel also offers
Pen Tilt, Rotation and Stylus Wheel for angle and roundness.

Scripts can supply samples as objects or arrays:
`[x,y,pressure,tiltX,tiltY,rotation,timeMs,wheel]`. Angles are degrees.
Wheel and pressure run from 0 to 1. For example:

```json
{"op":"paint.stroke","size":19,"seed":37,"points":[[8,12,0.19,22,34,350,0,0.1],[23,39,0.72,-53,23,10,0,0.72],[45,8,0.95,0,-69,128,0,0.9]],"brush":{"shapeDynamics":{"enabled":true,"brushProjection":true},"transfer":{"enabled":true,"flow":{"control":"stylusWheel"}}}}
```

SDL touch events provide pressure, not live tilt, rotation or wheel
readings. Use a fixed pose or script for those axes.

**Alt/Option+M** opens Smoothing and Airbrush for the Round Brush and Eraser.
Increase Amount to steady a shaky line. Stroke Catch-Up brings the brush
toward a held pointer; Catch-Up on Stroke End takes it to the release
point. Pulled String instead waits until the pointer pulls the string
taut and leaves the tip behind on release. Adjust for Zoom keeps the
string length constant on screen. Speed spacing puts dabs farther apart
as you move faster. Disable Pointer timing to use distance-only input.

Turn on **Airbrush Build-up** to keep painting or erasing while the
pointer stays still. Rate sets deposits per second; Flow sets how much
each deposits. Try 10 Hz and 20% flow. Build-up requires timing and
enables it automatically. Escape cancels the entire stroke, including
the held portion. For Multichannel erasing, target one ink first.

To script a half-second hold, repeat the position with a later time:

```json
{"op":"paint.stroke","size":32,"flow":0.2,"brush":{"buildUp":true,"buildUpRate":10},"points":[{"x":40,"y":40,"time":0},{"x":40,"y":40,"time":500}]}
```

In scripts use `time` in milliseconds on objects or the seventh value in
an array. Omit pressure for a mouse or set `pressurePresent` to false.
Use `brush.spacingEnabled:false` for speed spacing. A top-level
`smoothing:false` turns off corner rounding too, while `smoothing:0`
retains it.

```json
{"op":"paint.stroke","size":14,"seed":37,"brush":{"smoothing":{"amount":0.25,"catchUp":true,"catchUpOnEnd":true}},"points":[{"x":5,"y":11,"time":0},{"x":18,"y":34,"time":17},{"x":35,"y":7,"time":34},{"x":35,"y":7,"time":284},{"x":69,"y":11,"time":301}]}
```

**Mixer Brush:** On an 8-bit RGB, grayscale, Lab or CMYK raster, choose
the Round Brush and press **Alt/Option+X**. To change only specific
color channels, select them in Channels before painting. Mixing happens
in the document's color model. You can also paint a layer mask, Quick Mask
or one saved, spot or Multichannel ink channel. On those targets the
brush mixes grayscale values, even with Sample All Layers on.
Adjust Wet, Load, Mix and Flow with the arrows
(Shift changes ten points). The preview paints across three swatches.
**L** loads the foreground color, **C** cleans the brush and **Enter**
applies the settings. **Escape** cancels the dialog or a live stroke.
Press **B** to return to the regular Brush.

**Alt/Option+click** picks up a 64×64 image of the paint under the tip.
A successful spatial sample adds one history step without changing pixels,
as in PhotoCraft. An empty sample adds none.
Turn on Solid Colors Only to pick a single color instead. Sample All
Layers supports flat raster stacks. Clean After Stroke clears picked-up
paint; Load After Stroke refills the reservoir unless you explicitly
cleaned the brush. Spatial sampling accepts diameters up to 1024 px.

For scripts, set `target` to `"mask"`, `"quickMask"` or `{"channel":0}`
on `paint.mixerBrush` and `brush.mixer.sample`. Without a target, a stroke
follows the selected channel but spatial sampling reads the current layer.

Scripts can use `paint.mixerBrush`, `paint.mixerLoad`, `brush.mixer.sample`,
`brush.mixer.load`, `brush.mixer.clean` and the `brush.mixer.autoLoad`,
`autoClean` and `sampleAllLayers` switches. For example:

```json
{"op":"paint.mixerBrush","color":"#2266bb","size":24,"wet":65,"load":75,"mix":50,"flow":80,"points":[[20,50],[140,50]]}
```

**Brush picker:** With the Round Brush or Eraser on an RGB layer,
press **Alt/Option+K** to browse 39 built-in brushes or reopen the
last library. To import Photoshop brushes, press **Alt/Option+I**,
enter a local `.abr` path and press Enter. In the picker, press **F**
to switch between imported and built-in brushes.
Use the arrows to preview brushes (Shift jumps ten), then Enter to
apply or Escape to keep your current brush. Importing another library
replaces the list, not the current tip. The picker shows how many
records were skipped.

In scripts, `tools.setBrush` sets defaults for later strokes in the
same batch. A stroke can override them without changing `brush.get`.
For example, these commands use a smaller brush for the first stroke:

```json
[
  {"op":"tools.setBrush","preset":"Hard Pencil","size":17},
  {"op":"paint.stroke","size":5,"points":[[10,10],[80,10]]},
  {"op":"paint.stroke","points":[[10,40],[80,40]]},
  {"op":"brush.get"}
]
```

This reads ABR versions 1, 2 and 6–10 (subversions 1 and 2). Modern
libraries can include named round or sampled tips, folders, pressure
and fade controls, scattering, Dual Brush, Brush Pose, wet edges and
airbrush settings. The picker shows a stroke preview. Applying a preset
with captured tool settings also restores opacity, flow, blend mode,
pressure buttons and smoothing amount. Without those settings, picking
a brush keeps the current mode, opacity and pressure buttons.

Embedded textures are matched by ID, then by name. The picker previews
the actual pattern. Large textures are reduced to 1024 px on the longest
side, with scale adjusted to preserve the repeat distance up to 1000%.
If a pattern is missing or unreadable, the brush uses procedural paper
and the picker warns about incomplete settings. **Alt/Option+N** replaces
the imported texture; reapply the preset to restore it.

Bristle, erodible and specialized airbrush tip shapes are skipped. Captured
Mixer Brush settings apply when you use the mixer. Check the preview before
using an unfamiliar library. The file limit is 256 MiB. Tips and individual
pattern planes share a decoded source budget of 128 Mi pixels.
Sample grids over 2500 px on either side are reduced; the original
painting diameter is kept up to 5000 px. Run
`./openshopblood --abr brushes.abr` to print one JSON object per
preset, including the folder path, `captured` flag, mode and brush
settings. Use its `brush` and `mode` fields in a `paint.stroke` command.

With the RGB Round Brush or Eraser active, **Alt/Option+Shift+I** saves
the current brush as a single preset. **Alt/Option+Shift+K** exports the
imported library, keeping its folder paths, not edits to the active brush.
Enter a **new** `.abr` path; neither command overwrites files. To convert a
library without opening the editor:

```sh
./openshopblood --abr-export original.abr converted.abr
```

Output is ABR 6.2, not a backup. It includes readable presets and the
decoded tips and textures, not skipped records or original high-resolution
planes. Procedural textures become tiles. Custom response curves, build-up
rate, legacy aliasing, eraser state and nonstandard blend modes may change.

To make a sampled tip, select a mark on the RGB canvas and press
**Alt/Option+B** with the Round Brush or Eraser active. The tip uses the
visible composite: dark pixels paint more, white and transparent pixels
don't paint, and soft selection edges fade the tip. Deselect to paint
outside the source. The current diameter controls stamp size. Press
**Alt/Option+B** again to restore the round tip. This is a temporary tip,
not a saved preset. Selections can be up to 4096 pixels on each side.

Scripts can use `brush.tip` and `brush.dualBrush.tip` independently.
Provide row-major coverage from 0 to 1 or base64 little-endian u16 samples:

```json
{"op":"paint.stroke","size":27,"color":"#176bca","points":[[8,12],[69,34]],"brush":{"tip":{"sampled":{"width":3,"height":2,"data":[1,0,1,0.3,1,0.5]}},"angle":32,"roundness":0.65,"flipX":true}}
```

To fill Red and Blue while keeping Green, then copy the resulting Red
component to a named channel:

```json
[
  {"op":"channel.target","colors":[0,2]},
  {"op":"edit.fill","color":"#4288c4","opacity":65},
  {"op":"channel.duplicate","channel":"red","name":"Edited Red"},
  {"op":"channel.target","channel":"composite"}
]
```

For a single command, pass `"target":{"color":1}` or
`"target":{"colors":[0,2]}` to `paint.stroke` or `edit.fill`.
These overrides leave the panel target unchanged.

### Apply Image and Calculations

**File > Apply Image** blends a source into the active raster or targeted
channel. Choose the target in Channels before opening the dialog.
**File > Calculations** blends Source 1 onto Source 2 and sends the
result to a new alpha channel, a selection or a new one-ink document.
Both dialogs show a live canvas preview. Toggle **Preview** or press
Alt+P to compare with the original. Calculations shows the grayscale
result for all three destinations. Enter applies; Esc cancels.

Click the tab, layer or channel buttons to cycle sources; Shift-click
goes backward. Choose **Vector** to read a layer's vector path without
its display feather, density or visibility. The separate Mask row uses
the same controls. Click **Blend** to pick a mode, or the opacity bar
to set the amount. Add and Subtract expose Scale and Offset; Alt-click
Offset for single steps.

On a single opaque Lab8 raster, choose **Lab**, **Lightness**, **a** or
**b** as the source. Select the actual layer to read stored Lab values
or **Merged** to use the rendered colors. The two can differ outside
the sRGB gamut. Calculations reads a Lab composite as luminosity;
Apply Image into an alpha channel averages its three components.
Use individual channels rather than a full Lab target for Darker Color
and Lighter Color. Calculations rejects those modes with Lab sources.

For flat or layered coated CMYK8 rasters, choose **CMYK**, **Cyan**, **Magenta**,
**Yellow** or **Black**. Pick a layer to use its stored inks or **Merged**
to use the rendered colors separated back into CMYK. Apply Image works
on plate tones: Multiply adds ink. Choose the target plates in Channels
before opening the dialog. Calculations and Apply Image to an alpha
channel read a CMYK composite as luminosity. To use the Black plate
alone as a mask, select **Black** in the Mask row.

Example: use the green channel of another tab to screen the artwork,
then calculate a difference mask without flattening the artwork.

```json
{"commands":[
  {"op":"open","path":"lighting.psd"},
  {"op":"open","path":"art.psd"},
  {"op":"image.applyImage","source":{"document":0,"channel":"green"},
   "blending":"screen","opacity":45,"preserveTransparency":true},
  {"op":"image.calculations","source1":{"channel":"red"},
   "source2":{"channel":"blue"},"blending":"difference",
   "mask":{"document":0,"channel":"red","invert":true},
   "result":"newChannel","name":"Difference"},
  {"op":"save","path":"lit.psd"}
]}
```

Source tabs must be the same size. Batch also accepts flat fields such
as `source1Channel`, `source2Document` and `maskInvert`. Use
`"channel":"vectorMask"` in a source, mask, Duplicate Channel or Load
Selection command. Results can be
`newChannel`, `selection` or `newDocument`. These operations currently
support up to 33,554,432 canvas pixels.

### Transfer a channel or selection between tabs

In Channels, **Shift-click Copy** to send the targeted channel or
composite to a same-size tab or a new grayscale document. Hold Alt as
well to invert. **Shift-click Save** to store the current selection in
another tab. **Ctrl/Cmd-click Load** to load the target of another tab
as a selection here. Scroll the tab list if needed; Esc cancels.
Undo in the tab that received the change.

In a script, `document` is the zero-based destination for
`channel.duplicate` and `select.saveSelection`, or the source for
`select.loadSelection`. Transfers between tabs keep the active tab.
Duplicating to `"new"` opens and activates a Gray document.

```json
{"commands":[
  {"op":"open","path":"art.psd"},
  {"op":"open","path":"lighting.psd"},
  {"op":"channel.duplicate","channel":"green","document":0,"name":"Light"},
  {"op":"document.activate","document":0},
  {"op":"select.loadSelection","channel":"composite","document":1},
  {"op":"select.saveSelection","name":"Luminosity"},
  {"op":"save","path":"art-with-masks.psd"}
]}
```

### Split and merge channels

Open a single-layer RGB image, then choose **Channels > Split**.
If a spot is selected, click RGB first. Each component opens as an
editable Gray tab, followed by extra channels. Paint, erase or fill a
plane and save as PSD or TIFF to keep it grayscale. **Merge** in a Gray tab
combines the first three same-size Gray tabs in opening order as RGB.
Desktop keeps the source tabs. Use **File > Convert to RGB** before
using tools that introduce color. Merge requires flat Gray tabs.

Batch commands close the sources by default. For example, swap red
and blue while keeping the original open:

```json
{"commands":[
  {"op":"open","path":"source.psd"},
  {"op":"channel.split","closeOriginal":false},
  {"op":"channel.merge","documents":[3,2,1]},
  {"op":"save","path":"swapped.psd"}
]}
```

Use `{"op":"document.activate","document":0}` for the first tab.
Split reports new tab indices. Merge accepts distinct zero-based
indices; each source beyond the color planes becomes a named alpha channel,
not a transparency mask. Split and merge each allow up to 67,108,864
total plane samples. Merge supports RGB8, Lab8 and CMYK8 from flat Gray8 inputs.

### Coated CMYK

Choose **File > Convert to CMYK** on a single opaque sRGB raster or
open a CMYK8 raster PSD (untagged or PhotoCraft Coated).
The RGB preview is separate from the saved plates. In Channels, click
**K** to inspect Black alone or **All** for the color preview. Shift-click
to combine plates. On a flat document, Ctrl/Cmd-click a plate to load
it as a selection.

Use **+Layer** to paint on a transparent CMYK raster above the artwork.
CMYK8 PSD and layered TIFF/BigTIFF preserve ink and transparency samples
outside the canvas. A Mixer Brush stroke on a transparent CMYK layer can
extend across the canvas edge. Save with layers enabled to keep that data.
RGB8 Mixer Brush strokes also pick up and deposit color beyond the
canvas edge. Use PSD to retain these pixels.
For ordinary Brush and Eraser strokes on RGB8 and CMYK8 rasters, the
paintable rectangle encloses both the canvas and the layer's nontransparent
pixels. Strokes can cross the gap to a displaced layer. Transparent padding
alone does not extend that rectangle.
The Eraser removes opacity on the new layer without clearing the ink
underneath. Click its eye to compare with the original, and save as PSD
to keep the stack. Use **Layer > Layer Mask** to hide or reveal pixels
without changing the four ink plates. Select the mask thumbnail and
paint black to hide or white to reveal. Shift-click the thumbnail to
toggle the mask. Save as PSD to keep the mask editable. **Apply** and
**From Transparency** re-separate the layer through RGB like PhotoCraft,
so these two commands can change the original plate values.

Use **Layer > Toggle Clipping** (Ctrl/Cmd+Alt/Option+G) to confine
the active layer to the base below it. Clip several layers in a row to
reuse that base. Releasing a member also releases the clipped layers
above it. In Blending Options on the base, turn off **Blend Clipped
Layers as Group** to blend each member against the image separately.
CMYK raster stacks support the 27 PSD blend modes, including Dissolve,
the six modes that mix channels, and reduced Fill in the special eight.
When a visible layer mixes channels, the composite goes through RGB;
the individual layers keep their original inks.

In CMYK, **Ctrl/Cmd+G** wraps the active layer in a folder; use
**Ctrl/Cmd+Shift+G** to ungroup it. **Layer > New Group** creates an
empty folder. With an expanded folder selected, **+Layer** adds a child.
By default a folder passes its backdrop through to the children. Choose
Normal instead to blend the children in isolation. Folder opacity and
pixel masks control how much of the result reaches the image.

Use **Image > Image Size...** to resample an RGB8 document. Type
the width or height in pixels; turn off Link sides for independent
dimensions. Use the arrows beside Resample to choose the filter. Masks
use Bilinear even when the image uses Nearest Neighbor. **Image > Canvas
Size...** moves the canvas edges without resampling. Pick one of nine
anchors and choose how a locked Background fills the added area.
Normal layers keep pixels outside a smaller canvas. Tab switches fields,
Up/Down adjust by one (Shift: ten), Enter applies and Escape cancels.
A dimension change clears the selection; undo restores it.

To change print resolution without changing any pixels, edit only
**Resolution** (1 to 30,000 ppi). Check **Keep print size** to recalculate
both pixel dimensions from the original print size instead. Editing a
pixel dimension takes precedence. PSD and TIFF store the resolution.
Scripts can also use fractional ppi, `"resample":"none"` to ignore pixel
dimensions, or `"units":"pt"` for points at the input resolution. For
example, `{"op":"image.imageSize","resolution":144,"keepPrintSize":true}`
doubles each dimension of a 72 ppi document.

Choose **Preserve Details** when enlarging to sharpen after resampling.
The **Reduce Noise** field appears when either dimension grows. Enter a
percentage from 0 to 100. **Automatic** uses the same enlargement without
noise reduction. Both use Bicubic Sharper for reductions. For example,
`{"op":"image.imageSize","percent":200,"resample":"preserveDetails","noise":43}`
applies the special 2x anti-ringing passes and 43% noise reduction.

**Scale styles** is on by default. Image Size multiplies effect sizes
and distances by the average of the two pixel scale factors, retaining
fractions. Set `"scaleStyles":false` to keep effects at their original
size. Mask feathering and shape strokes still follow the image.
Shapes and fill layers stay editable. If you stretch only one axis,
Image Size adjusts gradient angles and redraws pattern fills at the
new scale instead of stretching their tiles.

To resize only the effects, open **Blending Options > Layer Effects >
Scale Effects...** on a styled layer. Type a percentage from 1 to 1000
or drag the slider. Preview compares against the original style; Apply
commits all edits in the dialog together. The equivalent script command
is `{"op":"layer.layerStyle.scaleEffects","scale":150}`. This command
rounds pixel dimensions half up. At 100% it leaves fractions untouched.

Examples: `{"op":"image.imageSize","percent":50,"resample":"bicubicSharper"}`
and `{"op":"image.canvasSize","relative":true,"width":64,"anchor":"left"}`.
Both commands support RGB8 rasters, shapes, fills, editable text, embedded
Smart Objects, groups and adjustments without extra channels.
**Canvas Size** moves text. Cropped
letters return if you expand the canvas using the same anchor, even
after saving and reopening a PSD or layered TIFF. Editing the text
replaces its cached pixels. **Image Size** scales the text layer after
layout and warping, so stretching a document doesn't rewrap paragraphs.
A resolution-only change retains existing pixels and adjusts the text
transform. The legacy `resize_image` command changes font sizes instead.

To change RGB or CMYK pixels directly, open **Image**. In RGB, choose
**Levels** (Ctrl/Cmd+L), **Curves** (Ctrl/Cmd+M), or **Black & White**
(Ctrl/Cmd+Alt/Option+Shift+B), for example. A selection limits the edit
without being cleared. Use the Channels panel to restrict the edit to
one or more components. **Apply pixels** commits the preview in one
undo step. Escape cancels it. **Invert** (Ctrl/Cmd+I) applies immediately.
In RGB, select a raster layer's mask thumbnail first to edit its mask instead.

Choose **Image > Brightness/Contrast...** to adjust the active raster
with a smooth curve. Press **L** to switch to the legacy linear scale.
Tab switches sliders; arrows change the value by one, Shift+arrows by ten.
For example, `{"op":"image.adjustments.brightnessContrast","brightness":25,"contrast":30,"legacy":false}`
applies the modern curve. The older `brightness_contrast` command retains
its original behavior.

On CMYK8 rasters, **Image** offers Gradient Map, Hue/Saturation, Brightness/Contrast, Invert, Posterize, Threshold, Levels,
Curves, Channel Mixer, Color Balance, Selective Color and Photo Filter.
For example, target Black in Channels before using Threshold to change
only K. With all plates active, Threshold produces paper or black ink
alone. Selective Color requires at least two plates.

**Print note:** Like PhotoCraft, composite Levels and Curves, Selective
Color and Photo Filter pass through RGB. Separating back to CMYK can
change ink values even outside a selection. For Levels and Curves, target
individual plates to work directly on their tones. For color edits,
untargeted plates retain their original bytes.

The corresponding script commands use the `image.adjustments.` prefix.
For example, `{"op":"image.adjustments.exposure","exposure":0.5,"target":{"colors":[0,2]}}`
edits only red and blue. Use `"target":"mask"` for a layer mask.
On CMYK, `{"op":"image.adjustments.invert","target":{"colors":[0,3]}}`
inverts cyan and black without changing magenta, yellow or transparency.

To keep the settings editable instead, open **Layer > Adjustments...** in RGB to add Gradient Map, Hue/Saturation, Color and Vibrance, Light, Brightness/Contrast, Levels,
Curves, Exposure, Channel Mixer, Color Balance, Selective Color, Photo Filter, Black & White, Invert, Posterize or
Threshold. Select pixels first to limit
the adjustment with a mask. Use **Edit Tones...** on a Levels or Curves
layer to edit the master or individual red, green and blue channels.
In CMYK, choose **Layer > Brightness/Contrast...** directly. Reopen
either mode's adjustment with **Edit Tones...**. The PSD stores the
two slider values as integers and retains the **Use Legacy** setting.
For example, `{"op":"layer.newAdjustmentLayer.brightnessContrast","brightness":40,"contrast":30}`
creates an editable layer. Use `{"op":"layer.setAdjustment","legacy":true}`
to switch the active layer without retyping the values.

**Gradient Map...** maps shadows through highlights to a color ramp.
Use **Layer > Adjustments...** in RGB8 or **Layer** in CMYK8 for an
editable layer, or **Image** for a direct pixel edit. Click the ramp
to add a stop, drag its handle to move it, or use Up/Down to select a
stop. Tab cycles controls; Left/Right adjust them. Click the method
name to switch interpolation. Reverse changes the mapping without
moving stops. Dither reduces banding. Use **Edit Tones...** to return.
For example, try
`{"op":"layer.newAdjustmentLayer.gradientMap","source":{"method":"linear","stops":[[0,"#231b4b"],[0.375,"#da4721"],[1,"#fff29c"]]},"dither":true}`
then `{"op":"layer.setAdjustment","reverse":true}`.

For a mask edit, select the mask and use **Image > Gradient Map...**.
The PSD retains dithered mask pixels beyond the canvas. Expanding the
canvas can reveal those pixels. **Image Size** also resamples them.

**Hue/Saturation...** works on RGB8 and CMYK8. For a direct edit, open
**Image**. For an editable layer use **Layer > Adjustments...** in RGB or
**Layer** in CMYK. Pick **All** or a swatch, then drag the sliders.
On a swatch, four handles control the outer fade edges and the fully
affected interval. Select a number below the spectrum and use Left/Right
to separate overlapping handles. Up/Down switches ranges. **Colorize** (C)
keeps its own settings, and turning it off restores the master settings.
Try `{"op":"layer.newAdjustmentLayer.hueSaturation","reds":{"range":[315,345,15,45],"hue":20,"saturation":-25}}`.

**Color and Vibrance...** adjusts Temperature, Tint, Vibrance and Saturation.
On RGB layers, choose **White balance** and click a visible pixel that should
be neutral. **Use Legacy** (L) switches the color calculation. **Image >
Vibrance...** edits the selected pixels directly with the legacy calculation.
For example, create a layer with `{"op":"layer.newAdjustmentLayer.vibrance","vibrance":35}`
and sample a 5x5 area using `{"op":"layer.setAdjustment","eyedropper":{"point":"whiteBalance","at":[20,30],"size":5}}`.

**Light...** combines exposure (-5 to +5 EV), contrast, highlights,
shadows, whites and blacks (-100 to 100). Try
`{"op":"layer.newAdjustmentLayer.light","exposure":0.5,"highlights":-40,"shadows":25}`
and then `{"op":"layer.setAdjustment","whites":10}`. **Edit Tones...**
reopens all six settings. In CMYK8 this creation command makes a
Brightness/Contrast layer instead and reports any lost settings.

On an Exposure layer, **Edit Tones...** reopens the stops, offset and
gamma controls. Tab moves between controls, the left and right arrows
fine-tune values, and Shift increases the step. Escape cancels the preview.
Use **Fewer Levels** / **More Levels** for Posterize and **Lower Cutoff**
/ **Raise Cutoff** for Threshold. Save as layered PSD to keep editing.

In CMYK, use **Layer > Channel Mixer...** directly. In either color mode,
choose the output channel across the top, then drag the source percentages
and constant. Tab selects the next slider. Arrow keys change the value by
one percentage point, or ten with Shift. **Edit Tones...** reopens the
selected mixer. In RGB, **Mono** starts with 40% red, 40% green and 20%
blue. Imported monochrome CMYK mixers render to black ink; turn off
monochrome to edit their channels.

For a color cast, choose **Color Balance...** under **Layer > Adjustments**
in RGB, or directly under **Layer** in CMYK. Choose Shadows, Midtones
or Highlights and drag toward the color you want to add. The three
ranges work together. **Preserve Luminosity** is on by default.
Use **Edit Tones...** to revise a saved adjustment, or Escape to
discard the preview.

To target one color family, choose **Selective Color...** from the
same menu. Pick a range such as Reds or Neutrals and adjust Cyan,
Magenta, Yellow and Black. **Relative** scales the change by the ink
already present. To tint pure white, select **Whites** and **Absolute**.
Each range retains its settings. **Reset** clears all nine ranges.

For a warm or cool tint, choose **Photo Filter...**. Pick one of 20
swatches or mix a custom color with Red, Green and Blue. Drag Density
to adjust the strength. Turn off **Preserve Luminosity** to let the
filter darken bright areas. Tab selects the next slider; Shift+Arrow
changes it by ten. Use **Edit Tones...** to revise the filter later.
For **Darker Color** and **Lighter Color**, OpenShop uses the same
transfer rounding target across platforms: PhotoCraft on Apple silicon.

In RGB, choose **Black & White...** to control how each of six color
ranges converts to gray. **Auto** estimates the mix from the whole
image below the adjustment, even when a selection limits the effect.
Enable **Tint** and adjust Red, Green and Blue for a toned print.
Use **Edit Tones...** to reopen the controls. Like PhotoCraft, OpenShop
can edit a Black & White layer imported in CMYK but only creates new
ones in RGB.

Use **Layer > Invert Layer** or **Posterize Layer** to adjust the
CMYK image without painting over the original inks. A selection becomes
the adjustment mask. Posterize starts at four levels; select its row
and use **Layer > Fewer Levels** or **More Levels** to change it.
Both adjustments stay editable after a PSD round-trip.

For CMYK **Levels Layer** or **Curves Layer**, open the Layer menu.
Choose **All** for the master adjustment or **C**, **M**, **Y**, **K**
for one ink. Levels has input and output endpoints and a midtone slider.
Use Left/Right for fine changes. In Curves, click to add a point, drag
to move it and press Backspace to remove it. **P** switches to pencil
drawing, **S** smooths the current map and **P** again fits a spline.
Fitting is approximate. **Enter** applies the preview as one undo step;
**Esc** cancels. To revise an existing layer, select it and choose
**Layer > Edit Tones**.

Layered CMYK supports raster layers, nested folders, clipping and pixel masks,
not vector masks, effects or arbitrary profiles. Convert to RGB and
Split still require a single opaque raster. Apply Image can extend
coverage on a transparent layer. Enable **Preserve transparency** to
keep the existing alpha, or target individual plates to edit only those inks.

Paint directly with Brush, Eraser or Alt/Option+Backspace (foreground
fill). Only targeted plates change. **Ctrl/Cmd+2** returns to the
composite; **Ctrl/Cmd+3 through 6** select C, M, Y and K respectively
while Channels is open. To fill with pure process black rather than
the profile's RGB black separation, use this batch command:

```json
{"op":"edit.fill","color":"#000000","colorCmyk":[0,0,0,1]}
```

The four numbers specify ink densities from 0 (paper) to 1 (solid).
For separate Grayscale documents, **Split**, paint in the Gray tabs, then
**Alt/Option-click Merge**. This combines the first four matching Gray
tabs in Cyan, Magenta, Yellow, Black order and retains the input tabs.
Save as PSD to keep the plates. Converting back to RGB discards them.

Batch operations include `{"op":"layer.new.layer","name":"Glaze"}`,
`layer.hideLayers`, `layer.showLayers`, `image.mode.cmyk`, `channel.split`,
`{"op":"channel.merge","mode":"cmyk","documents":[0,1,2,3]}`,
and `image.mode.rgb`.

### Lab color

Use **File > Convert to Lab** on a single sRGB raster, including one with transparency, or open a
single-raster Lab8 PSD. **Channels > Split** opens Lightness, a and b
as editable Gray tabs. **Shift-click Merge** in Gray to combine the
first three matching Gray tabs as Lab rather than RGB. The PSD layer
keeps the original Lab samples, even when the preview clips colors.
Split uses the rendered composite, not the raw layer.

To edit the stored samples directly, use Brush, Eraser or Alt+Backspace
on **Lab**, **L**, **a** or **b** in Channels. Shift-click to combine
components. Click an eye to change visibility without changing saved
pixels. On an unlocked Lab layer, the Brush paints over partial transparency and the Eraser changes alpha without discarding the stored color. Convert to RGB before adding layers.

Batch equivalents: `image.mode.lab`, `image.mode.rgb`, and
`{"op":"channel.merge","mode":"lab","documents":[0,1,2]}`.
Conversion uses the default profiles, relative intent and black point
compensation. Custom profile conversion is not supported.

For example, fill the chroma channels without changing Lightness:

```json
{"op":"edit.fill","target":{"colors":[1,2]},"color":"#4288c4","opacity":71,"mode":"softLight"}
```

### Joint RGB or Lab and alpha editing

With the RGB or Lab Background active, Shift-click one alpha channel to
add it to the composite or the selected color components. You can also
target the alpha first and Shift-click a color target. Both targets highlight.
Shift-click again to remove a target. A Brush stroke paints the chosen
color into the color channels and black into the alpha; Eraser writes white into the
alpha. Undo or cancel restores both together. Solid fills change only
the color components. Spot inks cannot join an RGB target.

```json
[
  {"op":"channel.new","name":"Matte","fill":"white"},
  {"op":"channel.target","channel":"green","extend":true},
  {"op":"paint.stroke","points":[[15,18],[138,66]],"color":"#4288c4","size":26},
  {"op":"channel.list"}
]
```

### Merge Spot

Select a spot row, then **Shift-click Merge** in the Channels header.
On RGB this **flattens the layers** and prints the spot into the new
Background, leaving other channels intact. Solidity controls how much
of the ink color replaces rather than multiplies the underlying color.
In Multichannel the remaining plates define the image, so the command
removes a plate and rebuilds the preview. The last plate is protected.
Undo restores the layers and spot. In scripts use
`{"op":"channel.mergeSpot","channel":"Varnish"}` with the spot's name
or zero-based index.

### Quick Mask

Press **Q** to edit a selection as a temporary grayscale mask. Paint white
to select or black to clear, then press **Q** again to return to a
selection. With no initial selection, the default mask starts clear;
entering and leaving without painting does not select the whole canvas.
**V** now activates Move.

Under **View > Channels**, switch between tinting masked and selected
areas, hide the tint, change its opacity, or use **Set FG** for its color.
**Copy** creates a persistent alpha channel. **Load** makes a selection
to constrain further painting. Alt-click either to invert. The overlay
is display-only; save a copy of the mask as a channel before closing
the document if you need to keep it.

Scripts can toggle with `select.editInQuickMaskMode` (optional `on`),
use `"channel":"quickMask"` with `channel.options`, `channel.setVisible`,
`channel.duplicate` or `select.loadSelection`, and paint with
`paint.stroke` or `edit.fill`. Exit Quick Mask before resizing or
changing document mode.

### Multichannel inks

Open a flat 8-bit Multichannel PSD or choose **File > Multichannel** on
a single RGB raster. Conversion composites over white and separates into
Cyan, Magenta and Yellow. Existing alpha channels follow the inks, up
to 16 channels total. Undo restores RGB.

**File > Convert to RGB** (script: `image.mode.rgb`) makes a Background
layer. With exactly three inks it inverts the plates in order to recover
RGB, ignoring their display colors. With other counts it uses the printed
appearance without alpha overlays. In both cases it keeps named alpha
channels in the RGB PSD. Undo restores the separations and targeted ink.

Use **File > Next ink** to cycle through individual inks and all inks.
Ctrl/Cmd+2 targets all inks; Ctrl/Cmd+3 through 9 address the first seven
channels. Alpha channels are not printable. With the Type tool, click
once, type, then press Ctrl/Cmd+Enter. Horizontal point text increases
ink density through the previous selection and selects the letters.
Undo restores both the channels and the selection. The preview layer
is locked. **Save as PSD to keep separations**; PNG exports the preview.

For painting on an opened separation, pick a channel first, or explicitly
target all inks with Ctrl/Cmd+2. **B** paints with a round tip; **E**
paints the background color. Escape cancels a drag, and one Undo reverts
the whole stroke. Alt/Option+Backspace fills the selection with the
foreground; Ctrl/Cmd+Backspace uses the background. With no selection
the fill covers the canvas. A single targeted alpha channel can also be
painted; painting all inks leaves alpha channels alone.

Scripts use `image.mode.multichannel`, `channel.target` (set `channel` to
a zero-based index, name or `"composite"`) and `type.commit`. Inline
`type.createSelection` accepts `fillInks:true` for point type. For example,
after opening a Multichannel PSD with at least two channels:

```json
[
  {"op":"channel.target","channel":1},
  {"op":"edit.fill","color":"#7a3bc1","mode":"multiply","opacity":71},
  {"op":"paint.stroke","points":[[30.5,12.5],[130.5,80.5]],"size":19,
   "color":"#c080ff","opacity":0.6,"hardness":0.4}
]
```

Fill opacity is a percentage; Brush opacity, hardness and flow are 0–1.
After RGB separation the Brush targets all inks until a row is chosen.
On an imported PSD, target a row before scripting a Brush stroke. See
[tested limits](docs/photocraft-parity.md#multichannel-psds).

### Bitmap and Indexed Color PSDs

Open flat, single-channel 1-bit Bitmap or 8-bit Indexed Color PSDs with
Ctrl/Cmd+O. Save to a **new PSD** to keep the mode and color table. The
editor works on expanded pixels. Saving thresholds Bitmap pixels over white
and maps Indexed Color edits to the existing palette without dithering.
Files with additional channels are not supported. Profiles and other
metadata may not survive. Use **File > Convert to RGB** before adding
layers or saving edits that need colors outside the palette. Undo restores
the original mode.

In either mode, click with **T** and commit horizontal point text to paint
the only visible, unlocked image layer and select the letters. An earlier
selection clips the paint but not the new selection. Use **TM** to select
without painting. Vertical or boxed text stays editable and requires RGB
conversion before saving a layered PSD.

Scripts can use `{"op":"type.commit","text":"MASK","x":18,"y":72,"size":48,"color":"#ff0000"}`
to perform the Type tool gesture. In these two modes it reports `filled`,
`selected` and `bounds` for horizontal point text. For editable layers,
use `{"op":"image.mode.rgb"}` before `type.create`.

### Type Mask

Choose **TM** (Alt/Option+T), then click for point text or drag for a box.
The red overlay leaves the letters clear. Use **Horizontal** to switch to a
vertical column. Press **Select** or Ctrl/Cmd+Enter to select the letters
without adding a layer. Esc cancels. Undo restores the previous selection.
When starting a mask, hold Shift to add, Alt/Option to subtract, or both to
intersect. A mask can start outside the canvas; use Transform Selection to
move the rest of the letters into view.

```json
{"op":"type.createSelection","text":"MASK","x":12,"y":90,"size":48,"antialias":"sharp"}
```

Use `"layer"` with a type layer ID or name instead of supplying text to
select an existing layer's glyphs. Set `"removeLayer":true` to delete it in
the same operation. The default is to keep it. `operation` accepts `new`,
`replace`, `add`, `subtract` and `intersect`. Text color opacity does not
reduce coverage. The reply includes `selected` and `bounds` (left, top,
exclusive right and bottom, or null). Scripts now default to 12 px for both
`type.create` and `type.createSelection`; specify 36 for the former default.

### Editable type

When you type a letter and a supported combining accent in the same style,
Left, Right, Backspace and Delete treat them as one character. For example,
`e` followed by U+0301 looks like é, but the editable text retains both
code points. Script ranges still count them separately, so a script can
remove just the accent. If a bundled face lacks the mark, the editor can
use bundled DejaVu Sans for that pair without changing the selected font.

Commit the text with Ctrl/Cmd+Enter, then choose a conversion from **Layer**:

- **Create Work Path** leaves the type editable, replaces the current work
  path, clears the pixel selection and opens Paths. Save any existing
  work path first. Use **Edit Points** to adjust Bézier handles.
- **Convert to Shape** replaces the type on the same layer with a solid
  vector shape. The lettering is no longer editable as text. Use **Live
  Shape** for fill and stroke, or Undo to restore the text.

Both use the font outlines, including italic and Warp Text. Scripts can
target the active layer or pass a layer ID:

```json
{"op":"type.createWorkPath","layer":2}
{"op":"type.convertToShape","layer":2}
```

While editing with **T**, click **AA** in the options bar to cycle Smooth,
None, Sharp, Crisp, Strong, Windows and Windows LCD. None gives hard
edges. The two Windows choices preserve distinct PSD settings but use
the same coverage curve as Sharp on the bundled faces. Undo restores
the previous method and text selection.

Scripts accept `antialias` on `type.create` and `type.edit`. Use
`type.antiAlias.none`, `.sharp`, `.crisp`, `.strong`, `.smooth`,
`.windows` or `.windowsLcd` for a layer-wide change. Like
`type.orientation.horizontal` and `type.orientation.vertical`, these
accept a single `layer` ID or a `layers` array.

```json
{"op":"type.antiAlias.crisp","layers":[2,3]}
```

**Layer > Warp Text...** bends the glyph outlines without rasterizing the
type layer. W / Shift+W cycle the presets. Up/Down adjusts bend, Left/Right
adjusts horizontal distortion and Alt+Up/Down adjusts vertical distortion.
Hold Shift for steps of ten. V changes the axis. Backspace clears the warp,
R restores the initial preview, Enter commits and Esc cancels.
Use T to change the wording after applying a warp.

```json
{"op":"type.warpText","style":"arc","bend":40,"horizontalDistortion":10,"verticalDistortion":1,"orientation":"horizontal"}
```

Use `"style":"none"` to clear. Supply `layer` or a list of IDs in `layers`
to target other type layers. On type, `edit.transform.warp` accepts a
preset and an optional integer `"move":[dx,dy]`. Unlike `type.warpText`,
zero bend and zero distortions together remove the preset.

Press **T** and click for point text, drag for a paragraph box, or click existing text to edit it. Shift+T selects the filled rectangle. Choose a foreground color before creating text. While editing, use the options bar for font, size, italic, alignment, vertical layout and applying the foreground color.

Click **Horizontal** to switch to vertical type. Select letters and click
**Turn** (Ctrl/Cmd+Shift+R) to rotate Roman text clockwise along the column.
Without a selection, this changes the whole layer. Click **Vert** to return
to horizontal layout. The rotation setting is retained but only affects
vertical text. For scripts, use `{"op":"type.setStyle","range":[1,4],"rotateRoman":true}`.
`type.create` and `type.edit` runs also accept `rotateRoman`.

- Drag to select. Click twice for a word, three times for a visual line or column, four for a paragraph and five for all. Ctrl/Cmd+A, C, X, V and Z operate on text during editing.
- **ALL** (Ctrl/Cmd+Shift+A) and **Small** (Ctrl/Cmd+Shift+H) toggle all caps and small caps on the selection or whole layer. They change the display, not the underlying text. For example, an uppercase `ß` displays as `SS` but stays one editable character. Scripts accept `"caps":"normal"`, `"caps":"all"` or `"caps":"small"` on `type.create`, `type.setStyle` ranges and `type.edit` runs.
- **Bold** (Ctrl/Cmd+B) thickens the selected letters, or the whole layer without a selection. This is faux bold, independent of the chosen face. Scripts use `"fauxBold":true` on `type.create`, `type.setStyle` ranges or `type.edit` runs. Like PhotoCraft, Create Work Path and Convert to Shape keep the adjusted spacing but use the original outlines. To preserve the heavier ink, rasterize a duplicate instead.
- **Underline** (Ctrl/Cmd+U) and **Strike** (Ctrl/Cmd+Shift+U) toggle the selected letters, or the whole layer without a selection. Both also work on vertical and warped text. Scripts use half-open character ranges, not UTF-8 byte offsets. Use `type.edit` with `"replace":{"start":1,"end":3,"text":"X"}` to target an exact span, or `"runs":[{"start":0,"end":2,"underline":true}]` to decorate after editing. The font and italic buttons also act on the selection, or the whole layer when nothing is selected. Use the three bundled PostScript names and `fauxItalic` in ranges or edit runs. The legacy `italic` key still means synthetic italic, not an installed italic face.
- To recolor part of a layer, select the letters, choose a swatch or use the **P** color picker and click **Use FG**. With no selection this recolors the whole layer. Scripts accept `color` on `type.create`, `type.setStyle`, `type.setColor` and `type.edit` runs as `"#RRGGBB"`, `"#RRGGBBAA"`, normalized RGB(A) arrays or packed ARGB integers. Convert to Shape uses the first character's color for the entire shape; rasterize instead to retain all colors.
- **Super** (Ctrl/Cmd+Shift+=) and **Sub** (Ctrl/Cmd+=) toggle superscript and subscript. Alt/Option+Shift+Up or Down moves the baseline by 2 px. Ctrl/Cmd+Alt/Option with Left/Right changes width and Up/Down changes height by five percentage points. **Reset pos** restores normal script, zero shift and 100% scales. These controls target the selection or, without one, the whole layer.
- For example, on an editable H2O layer, use `{"op":"type.setStyle","range":[1,2],"baseline":"subscript","baselineShift":-2,"horizontalScale":110,"verticalScale":90}`. Scales are percentages; positive shifts raise horizontal text. Use `baselineShiftBy` to move mixed baselines together. The absolute fields also work in `type.edit` runs.
- The size buttons change the selected letters, or the whole layer without a selection. Alt/Option+Up or Down changes leading (line spacing) by 2 px. Undo these edits while typing with Ctrl/Cmd+Z.
- Alt/Option+Left or Right adjusts tracking on a selection, or kerning between two letters at the caret, in steps of 20 thousandths of an em. Ctrl/Cmd+Shift+K cycles Metrics, Optical and Off for the selection or whole layer. Optical measures the outlines of adjacent letters; it does not apply to upright columns.
- Scripts accept `kerning` as `"metrics"`, `"optical"`, `"off"`, or a manual value from −1000 to 10000 (thousandths of an em) on type creation, style ranges and edit runs. To tighten the first pair by 20 from its current spacing, use `{"op":"type.edit","kernPair":{"at":1,"by":-20}}`. Positions count Unicode characters, not UTF-8 bytes.
- Scripts accept `size` in points, integer `tracking` and `leading` (points or `"auto"`) on `type.setStyle` ranges and `type.edit` runs, not as top-level `type.edit` metrics. At 144 ppi, a 31 pt size corresponds to 62 local pixels before the layer transform. Automatic leading follows each run's size at 120%. Use `trackingBy` or `leadingBy` on `type.setStyle` to keep differences between runs. The largest leading on the incoming line sets the distance between baselines.
- Return inserts a line break. Ctrl/Cmd+Enter commits one document edit; Esc cancels. Save to PSD or layered TIFF to keep type editable. Choose Layer > Rasterize Type before painting directly on it.
- The embedded fonts are Inter Regular, Inter SemiBold and JetBrains Mono Regular. Distribute [Inter's license](OFL-Inter.txt) and [JetBrains Mono's license](OFL-JetBrainsMono.txt) with builds. See [type compatibility limits](docs/photocraft-parity.md#editable-type).

Example batch job (`resize_image` rescales editable type; `invert_rgb` needs an unlocked raster):

```json
{"width":512,"height":240,"commands":[
  {"op":"type.create","text":"Café","box":[30,35,450,150],"align":"center","size":64,"font":"Inter-SemiBold"},
  {"op":"type.edit","text":"Café au lait"},
  {"op":"type.setStyle","range":[0,4],"font":"JetBrainsMono-Regular","size":52,"tracking":30,"underline":true,"color":"#d34c20"},
  {"op":"type.setStyle","tracking":15,"italic":true,"orientation":"horizontal"},
  {"op":"type.setColor","range":[5,12],"color":4280794016},
  {"op":"save","path":"live.psd"},
  {"op":"resize_image","width":768,"height":360},
  {"op":"type.rasterize"},
  {"op":"invert_rgb"},
  {"op":"save","path":"flat.png"}
]}
```

### Layer blending

Click the blend label on the Layers panel to cycle forward, Shift-click to go back, or use Shift+= / Shift+-. Groups include Pass Through. Blend changes support undo. The batch runner accepts `set_blend_mode` with a numeric `value`:

- 0–13: original OpenShop ordering (Normal through Exclusion)
- 14–19: Vivid Light, Linear Light, Pin Light, Hard Mix, Subtract, Divide
- 20–25: Darker Color, Lighter Color, Hue, Saturation, Color, Luminosity
- 26–32: Dissolve, Reflect, Glow, Negation, XOR, Paint.NET Burn, Paint.NET Dodge

Use `move_into_group` with a group index and `set_pass_through` with 1 or 0 on an active group. See [PhotoCraft parity](docs/photocraft-parity.md) for test scope and PSD limitations.

### Pattern fills and tiles

Choose **Layer > Fill Layer... > Pattern**. Click the left or right half of the name to cycle tiles. Drag the canvas to move the pattern, or use the scale, angle and phase controls (Shift for larger steps). **Link to layer** keeps the pattern anchored to the mask. **Snap to origin** resets its document offset. **Capture tile** uses the visible composite or a sharp rectangular selection. File > Open a compatible `.pat` to add tiles to the active document. PSD and layered TIFF retain the library and editable fill.

Batch example (replace the preset with a name from `pattern.import` or `edit.definePattern`):

```json
{"width":640,"height":480,"background":0,"commands":[
  {"op":"layer.newFillLayer.pattern","pattern":"Paper Noise","scale":200},
  {"op":"layer.fill.pattern.set","angle":25,"phase":[3.5,-9],"link":false},
  {"op":"save","path":"texture.psd"}
]}
```

`{"op":"export_pat","path":"tile.pat","name":"Weave"}` writes the visible composite or a sharp rectangular selection as a single RGB8 tile (up to 8000 pixels per edge). Empty captures are rejected. Use `{"op":"tile_pat","path":"tile.pat","value":0}` to repeat a zero-based library entry from the canvas origin on a new raster layer. This is not an editable pattern fill.

### Colour LUTs

Run `./openshopblood --script examples/sepia.json` to create `sepia.cube` in the working directory. The `lut_chart` command replaces the entire active raster with an identity chart; use a fresh document of width N squared and height N (2–64). Apply pointwise colour edits, then `export_cube` samples the RGB composite in red-fastest order. Spatial filters, masks and paint strokes won't produce reusable colour transforms.

See [PhotoCraft port notes](port/README.md) for the 8-bit limitation, compiler coverage and [upstream builds](https://github.com/storytold/photocraft/releases). This is not a full PhotoCraft port.

### CLI reference

```bash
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
- `src/canvas.blood`, `src/blend.blood`, `src/gradient.blood`, `src/selection.blood` — core raster, 33 blend modes, gradients, selections
- `src/filters.blood`, `src/adjust.blood` — 72 filters + 8 basic & 13 advanced adjustments
- `src/brush_engine.blood`, `src/wet_paint.blood`, `src/pixel_tools.blood` — 17 brush presets w/ dab cache, wet media simulation, 7 retouch tools
- `src/layers.blood`, `src/history_state.blood`, `src/channels.blood` — up to 1,024 layer nodes (nested isolated + opt-in pass-through groups, clipping, masks, adjustments), undo/redo snapshots, 16 alpha channels
- `src/path.blood`, `src/text.blood` — vector paths w/ 8x8 AA rasterizer & strokes, OpenShop mono stroke font (CC0-1.0)
- `src/jpeg.blood`, `src/jpeg_scale.blood` — native JPEG codec and rust2blood quality mapping
- `src/image_io.blood`, `src/psd.blood`, `src/tiff.blood` — PNG/PPM/PGM/TGA/BMP codecs and flattened/layered PSD and TIFF
- `src/document.blood` — document facade mirroring `openshop_api.h`, pattern fill, JSON batch runner
- `src/app_layout.blood`, `src/shortcuts.blood`, `src/sdl_ffi.blood`, `src/app.blood`, `src/main.blood` — SDL2 desktop shell, UI self-test, CLI
- `src/bench.blood` — 23-benchmark parity suite
- `src/*_tests.blood` — unit tests covering every module
- `docs/photoshop-parity.md` — honest parity report vs C `openshop` and Adobe Photoshop

## Safety & FFI Boundary

- Zero C engine sources.
- `src/sdl_ffi.blood` isolates the SDL service and pointer reads for surface dimensions, bounded clipboard text and the dummy video driver check. The live type renderer itself uses no FFI.
- `std.Unsafe` is provided explicitly at the root in `src/main.blood` (Blood refuses helpers that silently provide `std.Unsafe`).
