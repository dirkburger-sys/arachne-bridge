ARACHNE Bridge v0.4 — experimental spiderweb bridge

Preview a bridge while slicing in OrcaSlicer

1. In OrcaSlicer 2.5.3, open the menu beside File and choose Plugins. Use the arrow beside Install plugin to choose Install local plugin. Click Install local plugin and select arachne_bridge.py. If v0.3 is already installed, untick Activate for that version first, then accept Overwrite when installing v0.4.
2. Activate the plugin. When prompted, grant read access to OrcaSlicer's temporary model folder so the panel can read the generated toolpath. The ARACHNE Bridge Preview panel appears beside the workspace.
3. Open ARACHNE_Circular_Bridge_10p4mm.3mf and click Slice Plate. The panel in Preview shows the spiderweb for the sample bridge at Z 5 mm. The sample project uses a generic Klipper profile for previewing.
4. Use the Move slider to follow the order and read Z at each step. Toggle Tilted for an angled view and Travel to see repositioning. For projects with several bridge markers, change the Bridge number. The panel shows the latest completed slice. Slice the plate again after making changes.

The docked panel reads OrcaSlicer's generated G-code and displays the experimental candidate. It opens on Prepare and Preview. If you close it, open Plugins, expand the ARACHNE Bridge (experimental) row, and click the green Run triangle for ARACHNE Bridge Preview. For the bundled project, the expected candidate has 21 web segments and rises from Z 5.000 to 5.100 mm while extruding.

Open the standalone sample in OrcaSlicer

Drag sample_ARACHNE_PREVIEW_ONLY.gcode into an empty OrcaSlicer window to open Preview. It contains a synthetic 12 mm spiderweb at Z 5 mm. Zoom in on the web and use the horizontal slider to follow the move order. Turn on Travel in the legend to see positioning moves. Angle the view to inspect the Z ramps, or press C to show the G-code and read the Z coordinates. On older versions, keep the full vertical slider range selected to see the complete web across the small Z changes. The sample is for viewing only. Do not print it.

Export a standalone preview from your own project

The Windows / K1 Max workflow requires Python 3.10+ and uses the standard library.
Export a small test piece from OrcaSlicer. Use relative extrusion (M83), absolute XYZ (G90), and 0.20 mm layer height. Use a circular opening with a fully supported rim, approximately 10-15 mm across, with no other bridge region in the same feature block. Do not send the synthetic fixture to a printer.

From PowerShell in this folder:
  py -3 arachne_bridge.py "C:\path\test.gcode" --orca-preview "C:\path\test_ARACHNE_PREVIEW_ONLY.gcode"

Drag the new .gcode file into an empty OrcaSlicer window. It shows the selected bridge at its original coordinates, including the extrusion order, travel moves, and crossing lifts. The file contains the selected bridge and a viewer positioning move. Use it for viewing only. Keep the slicer configuration comments in the input export so OrcaSlicer can render strand thickness at the nominal layer height.

Bridge numbers count feature markers in the exported file. Use --bridge 2 to select the next marker, or --lift 0.08 to preview a different crossing lift. Preview export works without --apply or full-rim confirmation. For a top-down comparison of both bridge patterns, add --preview web.svg or run it on its own:
  py -3 arachne_bridge.py "C:\path\test.gcode" --preview web.svg

The SVG shows the XY layout. Use the G-code preview to inspect Z ramps. Re-export or select another bridge if the source is rejected.

ONLY after checking the entire previous layer, selected bridge, perimeter anchors, nominal layer height, available Z travel and following-layer clearance, an experimental copy can be generated:
  py -3 arachne_bridge.py "C:\path\test.gcode" --bridge 1 --z 5.0 --confirm-full-rim --apply --output "C:\path\test_WEB.gcode" --lift 0.10
Replace 5.0 with the actual reported bridge Z. Use a different output file. Inspect the modified G-code in an independent viewer that reads exported G-code, not the slicer's original pre-export preview. Do not run an unattended first test. No guarantee of bonding, safe clearance, or improved bridging. Abort if strands sag, are dragged, or detach. Raised crossings can interfere with the next layer. The script does not verify preceding or following solid geometry, firmware, limits, actual bead width, or material behavior. In particular do not use for TPU or valuable parts until independently validated. Start with PLA. A sparse web may be insufficient to support a subsequent dense layer.

The separate experimental G-code post-processing capability still ships in report-only mode (APPLY=False). Use the standalone CLI above for controlled test output. Native API reference: https://github.com/OrcaSlicer/OrcaSlicer/wiki/slicing

Algorithm: infer convex near-circular rim from a single external bridge feature; three offset rim-to-rim primary chords, polygonal rings, local positive Z ramps while extruding. Default crossing height 0.10 mm, ramp 0.80 mm each side plus crest, crossing speed capped at 10 mm/s. The 0.10 mm is an experimental candidate, not measured clearance. Nominal Z and feed rate are restored before original code resumes. Unsupported modes and geometry are rejected. Only one feature is changed. Other features and layers remain as originally exported. No automatic detection of all true openings, no collision solver, no fan or temperature changes.

Run synthetic tests: py -3 -m unittest -v
