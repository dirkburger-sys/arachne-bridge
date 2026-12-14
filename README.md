# ARACHNE Bridge

**Experimental spiderweb bridging for FDM 3D printers. It ships as an OrcaSlicer plugin and a standalone G-code tool.**

![Standard bridging vs ARACHNE bridging](media/comparison.jpg)

Standard slicers bridge a circular opening with parallel strands. Each strand spans the full gap, so the long ones sag. ARACHNE replaces that one bridge feature with a spiderweb:

- **three offset rim-to-rim chords**, which form a small triangular hub instead of six diameters stacked at the center
- **polygonal rings** whose vertices sit on those chords
- **small extruding Z ramps** (0.10 mm by default) wherever a strand crosses one that is already printed, so the nozzle passes over it instead of dragging through it

The result has a cleaner top surface and a tight web underneath, where standard bridging leaves sagging strands. Both parts in the photo above were printed with the same settings; only the bridge pattern differs.

🎥 **Demo video:** [media/arachne-bridge-demo.mp4](media/arachne-bridge-demo.mp4)

> [!WARNING]
> **This is experimental.** It does not guarantee bonding, safe clearance or better bridging. The script does not check the layers above or below, your firmware, machine limits, actual bead width or material behavior. Start with PLA, watch the first print, and stop if strands sag, drag or detach. Don't use it for TPU or for parts you can't afford to lose until you have tested it yourself.

## What's in here

| File | Purpose |
| --- | --- |
| [`ARACHNE_Bridge/arachne_bridge.py`](ARACHNE_Bridge/arachne_bridge.py) | Single-file OrcaSlicer plugin (docked preview panel + post-processing step) **and** standalone CLI. Standard library only. |
| [`ARACHNE_Bridge/test_arachne.py`](ARACHNE_Bridge/test_arachne.py) | Unit tests that run on synthetic G-code |
| [`ARACHNE_Bridge/ARACHNE_Circular_Bridge_10p4mm.3mf`](ARACHNE_Bridge/ARACHNE_Circular_Bridge_10p4mm.3mf) | Sample OrcaSlicer project with a 10.4 mm circular bridge |
| [`ARACHNE_Bridge/sample_ARACHNE_PREVIEW_ONLY.gcode`](ARACHNE_Bridge/sample_ARACHNE_PREVIEW_ONLY.gcode) | Synthetic 12 mm web for OrcaSlicer's G-code viewer. **Preview only. Do not print.** |
| [`ARACHNE_Bridge/sample_preview.svg`](ARACHNE_Bridge/sample_preview.svg) | Top-down view of the original bridge next to the ARACHNE web |
| [`ARACHNE_Bridge/README.txt`](ARACHNE_Bridge/README.txt) | Full usage notes |

![Original bridge vs ARACHNE candidate](ARACHNE_Bridge/sample_preview.svg)

## Quick start

### Preview it in OrcaSlicer (plugin)

1. In OrcaSlicer 2.5.3, open **Plugins → Install local plugin** and choose `arachne_bridge.py`.
2. Activate the plugin. When it asks, let it read OrcaSlicer's temporary model folder.
3. Open `ARACHNE_Circular_Bridge_10p4mm.3mf` and click **Slice Plate**. The **ARACHNE Bridge Preview** panel shows the web. Use the slider to follow the move order and toggle **Tilted** to see the Z ramps.

The built-in post-processing step ships in **report-only mode** (`APPLY = False`). It never changes your G-code unless you edit the script yourself.

### Standalone CLI

Requires Python 3.10+. Export your G-code with relative extrusion (M83), absolute XYZ (G90) and a 0.20 mm layer height. Your model needs a circular opening about 10–15 mm across with a fully supported rim.

Export a file you can view in OrcaSlicer (do not print it):

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --orca-preview "C:\path\test_ARACHNE_PREVIEW_ONLY.gcode"
```

Draw a top-down SVG comparison:

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --preview web.svg
```

Write an experimental printable copy. Run this only after you have checked the rim, the Z height and the clearance for the next layer:

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --bridge 1 --z 5.0 --confirm-full-rim --apply --output "C:\path\test_WEB.gcode" --lift 0.10
```

Other options: `--bridge N` picks which bridge feature to change, and `--lift 0.05–0.12` sets the crossing height. See [`README.txt`](ARACHNE_Bridge/README.txt) for the full workflow.

## How it works

1. **Find the bridge.** The script locates the Nth bridge feature in the G-code and checks that it is G90/M83, metric, unretracted, at a constant Z and made of parallel strands.
2. **Infer the rim.** It takes the convex hull of the strand endpoints and rejects anything that isn't a near-circular opening 5–18 mm across.
3. **Plan the web.** It lays out three offset chords plus rings at a 1.2 mm pitch. The web must use no more filament than the original bridge.
4. **Raise the crossings.** Wherever a strand crosses an earlier one, it gets a continuous Z ramp: 0.80 mm up, a flat crest, then 0.80 mm down, extruding the whole way, at 10 mm/s or slower. A crossing on top of a strand that is already raised is rejected.
5. **Splice it back in.** The script swaps in the new moves, then restores the original Z and feed rate. Every other feature and layer stays exactly as exported.

It does not detect every opening automatically, solve for collisions, or change fan or temperature settings.

## Running the tests

```powershell
cd ARACHNE_Bridge
py -3 -m unittest -v
```

## License

[MIT](LICENSE)
