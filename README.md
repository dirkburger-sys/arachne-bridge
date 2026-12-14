<div align="center">

# 🕸️ ARACHNE Bridge

**Spiderweb bridging for FDM 3D printers**

An OrcaSlicer plugin and standalone G-code tool. It replaces sagging parallel bridge strands with a web of chords and rings that hop over each other.

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![OrcaSlicer 2.5.3](https://img.shields.io/badge/OrcaSlicer-2.5.3-orange)
![Status: experimental](https://img.shields.io/badge/status-experimental-red)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

![Standard bridging (left) vs ARACHNE bridging (right)](docs/images/top-comparison.jpg)

*Same model, same settings. Left: standard bridging. Right: ARACHNE.*

</div>

---

## Results

The test piece is a 60 mm hexagonal plate on six 8 mm legs, with a **52 mm unsupported span**.

<p align="center"><img src="docs/images/hexagon-test-piece.svg" alt="Hexagon test piece dimensions" width="420"></p>

The underside shows the difference most clearly:

| Standard bridging | ARACHNE bridging |
| :---: | :---: |
| ![Standard bridging underside with sagging strands](docs/images/underside-standard.jpg) | ![ARACHNE bridging underside with a spiderweb pattern](docs/images/underside-arachne.jpg) |
| Long parallel strands sag and droop | Chords and rings form a tight web |

From the side, the standard bridge (left) droops in the middle, while the ARACHNE bridge (right) stays flat:

![Side view comparison](docs/images/side-comparison.jpg)

🎥 **[Watch the demo video](docs/media/demo.mp4)**

## How it works

A standard slicer fills a bridge with parallel strands. Every strand spans the whole gap, and the long ones sag. ARACHNE rewrites that single bridge feature in the exported G-code:

1. **Three offset rim-to-rim chords** form a small triangular hub instead of six diameters piled up at the center.
2. **Polygonal rings** are anchored on those chords, so every ring segment is supported at both ends.
3. **Extruding Z ramps** lift the nozzle about 0.10 mm over each strand that is already printed, so it passes over the strand instead of dragging through it.
4. The original Z height and feed rate are restored afterwards. **Every other feature and layer stays exactly as the slicer exported it.**

<div align="center">

![Toolpath in OrcaSlicer's preview](docs/images/orca-preview.png)

*The hexagon test piece's web toolpath in OrcaSlicer's preview.*

</div>

Safety checks are built in. The script refuses unless the G-code uses absolute XYZ, relative extrusion, metric units and unretracted filament at a constant bridge Z. The web must use no more filament than the original bridge, and a strand is never stacked on top of one that is already raised.

## Quick start

### Option 1: OrcaSlicer plugin (preview)

1. In **OrcaSlicer 2.5.3**, go to **Plugins → Install local plugin** and select [`arachne_bridge.py`](arachne_bridge.py).
2. Activate it. When it asks, let it read OrcaSlicer's temporary model folder.
3. Open [`examples/circular-10mm/circular-bridge-10.4mm.3mf`](examples/circular-10mm/circular-bridge-10.4mm.3mf) and click **Slice Plate**.
4. The **ARACHNE Bridge Preview** panel docks beside the workspace. Scrub the move order, tilt the view to see the Z ramps, and toggle travel moves on or off.

The plugin's post-processing step ships in **report-only mode** (`APPLY = False`), so it never changes your G-code on its own.

### Option 2: Command line

Requires Python 3.10+ and nothing else. Export your G-code with `M83`, `G90` and a 0.20 mm layer height.

To export a G-code file that is safe to view in OrcaSlicer (do not print it):

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --orca-preview "C:\path\test_PREVIEW_ONLY.gcode"
```

To draw a top-down SVG comparing the original bridge and the web:

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --preview web.svg
```

To write an experimental printable copy, use this only after you have reviewed the previous layer, the rim and the clearance:

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --bridge 1 --z 5.0 --confirm-full-rim --apply --output "C:\path\test_WEB.gcode"
```

📖 The full walkthrough and all options are in **[docs/USAGE.md](docs/USAGE.md)**.

![Original bridge vs ARACHNE candidate, top-down](docs/images/web-pattern-preview.svg)

## Repository layout

```
arachne-bridge/
├── arachne_bridge.py        # OrcaSlicer plugin + CLI (single file, standard library only)
├── tests/
│   └── test_arachne_bridge.py
├── examples/
│   ├── circular-10mm/       # Sample 3MF project + G-code for viewing only
│   └── hexagon-52mm/        # G-code used for the printed test pieces above
└── docs/
    ├── USAGE.md             # Full usage guide
    ├── images/
    └── media/demo.mp4
```

### Examples

| File | What it is |
| --- | --- |
| [`circular-bridge-10.4mm.3mf`](examples/circular-10mm/circular-bridge-10.4mm.3mf) | OrcaSlicer project with a 10.4 mm circular bridge, for trying the plugin |
| [`circular-web-12mm_PREVIEW_ONLY.gcode`](examples/circular-10mm/circular-web-12mm_PREVIEW_ONLY.gcode) | Synthetic web you can drag into OrcaSlicer's G-code viewer. **Do not print.** |
| [`hexagon-52mm_v0.5_EXPERIMENTAL_K1-Max.gcode`](examples/hexagon-52mm/hexagon-52mm_v0.5_EXPERIMENTAL_K1-Max.gcode) | The full print file for the hexagon test piece in the photos. Sliced for a **Creality K1 Max** with an experimental v0.5 hexagonal web. Review it before printing on any other machine. |

## ⚠️ Safety and limitations

This is an **experimental** tool that rewrites G-code. Treat its output the way you would treat hand-edited G-code.

- It does not guarantee bonding, clearance for the next layer, or better bridging on your setup.
- It does not check your firmware, machine limits, actual bead width or material behavior.
- The v0.4 script handles one **near-circular opening, 5–18 mm across**, per run.
- **Start with PLA** and watch the first print. Stop if strands sag, drag or detach.
- Don't use it for TPU or for parts you can't afford to lose until you have tested it yourself.

## Running the tests

```powershell
py -3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE) © 2026 Derek
