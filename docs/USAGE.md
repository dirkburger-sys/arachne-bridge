# Usage guide

Detailed instructions for **ARACHNE Bridge v0.4**. For an overview, see the [README](../README.md).

- [Preview a bridge while slicing in OrcaSlicer](#preview-a-bridge-while-slicing-in-orcaslicer)
- [Open the standalone sample](#open-the-standalone-sample)
- [Export a preview from your own project](#export-a-preview-from-your-own-project)
- [Generate an experimental printable copy](#generate-an-experimental-printable-copy)
- [Algorithm details](#algorithm-details)

## Preview a bridge while slicing in OrcaSlicer

1. In OrcaSlicer 2.5.3, open the menu beside **File** and choose **Plugins**. Use the arrow beside **Install plugin** to choose **Install local plugin**. Click **Install local plugin** and select [`arachne_bridge.py`](../arachne_bridge.py).
   If v0.3 is already installed, untick **Activate** for that version first, then accept **Overwrite** when you install v0.4.
2. Activate the plugin. When prompted, give it read access to OrcaSlicer's temporary model folder so the panel can read the generated toolpath. The **ARACHNE Bridge Preview** panel appears beside the workspace.
3. Open [`examples/circular-10mm/circular-bridge-10.4mm.3mf`](../examples/circular-10mm/circular-bridge-10.4mm.3mf) and click **Slice Plate**. In Preview, the panel shows the spiderweb for the sample bridge at Z 5 mm. The sample project uses a generic Klipper profile for previewing.
4. Drag the **Move** slider to step through the extrusion order and read Z at each step. Toggle **Tilted** for an angled view and **Travel** to see repositioning moves. In projects with several bridge markers, change the **Bridge** number.

The panel shows the most recent completed slice, so slice the plate again after you make changes.

The docked panel reads the G-code OrcaSlicer generates and draws the experimental web. It opens on both Prepare and Preview. If you close it, open **Plugins**, expand the **ARACHNE Bridge (experimental)** row, and click the green **Run** triangle for **ARACHNE Bridge Preview**.

For the bundled project, expect 21 web segments rising from Z 5.000 to 5.100 mm while extruding.

## Open the standalone sample

Drag [`examples/circular-10mm/circular-web-12mm_PREVIEW_ONLY.gcode`](../examples/circular-10mm/circular-web-12mm_PREVIEW_ONLY.gcode) into an empty OrcaSlicer window to open Preview. It contains a synthetic 12 mm spiderweb at Z 5 mm.

- Zoom in on the web and use the horizontal slider to follow the move order.
- Turn on **Travel** in the legend to see positioning moves.
- Tilt the view to inspect the Z ramps, or press **C** to show the G-code and read the Z coordinates.
- On older OrcaSlicer versions, keep the full vertical slider range selected so you can see the whole web across its small Z changes.

> [!CAUTION]
> This sample is for viewing only. Do not print it.

## Export a preview from your own project

Requires Python 3.10 or newer. The script uses only the standard library. This workflow was developed on Windows with a Creality K1 Max.

Export a small test piece from OrcaSlicer with:

- relative extrusion (`M83`) and absolute XYZ (`G90`)
- a 0.20 mm layer height
- a circular opening about 10–15 mm across, with a fully supported rim
- no other bridge region in the same feature block

Then, from PowerShell in the repository folder:

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --orca-preview "C:\path\test_ARACHNE_PREVIEW_ONLY.gcode"
```

Drag the new `.gcode` file into an empty OrcaSlicer window. It shows the selected bridge at its original coordinates, including the extrusion order, travel moves and crossing lifts. The file contains only the selected bridge plus one move that positions the viewer. Use it for viewing only.

Keep the slicer configuration comments in your exported file so OrcaSlicer can draw the strands at the nominal layer height.

### Options

| Option | Effect |
| --- | --- |
| `--bridge N` | Which bridge feature marker in the file to change (1-based). |
| `--lift 0.08` | Crossing lift to preview, 0.05–0.12 mm. |
| `--preview web.svg` | Also write a top-down SVG comparing both bridge patterns. Can be used on its own. |

The preview export works without `--apply` or full-rim confirmation.

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --preview web.svg
```

The SVG shows the XY layout only; use the G-code preview to inspect the Z ramps. If the source is rejected, re-export it or select another bridge.

## Generate an experimental printable copy

> [!WARNING]
> Do this **only** after you have checked the entire previous layer, the selected bridge, the perimeter anchors, the nominal layer height, the available Z travel and the clearance for the following layer.

```powershell
py -3 arachne_bridge.py "C:\path\test.gcode" --bridge 1 --z 5.0 --confirm-full-rim --apply --output "C:\path\test_WEB.gcode" --lift 0.10
```

- Replace `5.0` with the bridge Z the script reports.
- Write to a different output file.
- Inspect the modified G-code in an independent viewer that reads the exported file, not the slicer's original preview from before export.
- Do not run the first test unattended.

There is no guarantee of bonding, safe clearance or improved bridging. Abort if strands sag, get dragged or detach. Raised crossings can interfere with the next layer. The script does not verify the solid geometry before or after the bridge, your firmware, machine limits, actual bead width or material behavior. Don't use it for TPU or for valuable parts until you have validated it yourself. Start with PLA. A sparse web may not be enough to support the dense layer that follows.

The post-processing step built into the plugin still ships in report-only mode (`APPLY = False`). Use the standalone CLI above for controlled test output. OrcaSlicer native API reference: <https://github.com/OrcaSlicer/OrcaSlicer/wiki/slicing>

## Algorithm details

- Infers a convex, near-circular rim from a single external bridge feature.
- Lays three offset rim-to-rim primary chords, then polygonal rings.
- Adds local positive Z ramps while extruding wherever a strand crosses an earlier one. By default each crossing rises 0.10 mm, with a 0.80 mm ramp on each side plus a flat crest, and crossing speed is capped at 10 mm/s. The 0.10 mm is an experimental starting value, not a measured clearance.
- Restores the nominal Z and feed rate before the original code resumes.
- Rejects unsupported modes and geometry.
- Changes only one feature. All other features and layers stay as originally exported.

It does not automatically detect every true opening, solve for collisions, or change fan or temperature settings.

## Running the tests

The tests use synthetic G-code. From the repository root:

```powershell
py -3 -m unittest discover -s tests -v
```
