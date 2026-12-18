# 72 West | project guide

Start with blender/72west-master.blend and renders/final/night.png. Open reports/technical-validation.md for visual changes and limitations. reports/deliverables.csv lists absolute file paths and bytes. Both original WebP images are preserved.

## Editing

The building faces negative Y. Z is up and one unit represents a metre. The floor origins lie on the front datum at finish level. Select Floor_00 through Floor_09 to move a whole level. The roof has its own root. The master links components into both functional and floor collections. Use the root transform for movement. Toggle both collection paths if hiding shared components. Select a leaf object to place it, or edit its shared mesh to update the other instances of that size. Make the mesh single-user before changing one instance independently. The source curves are defined parametrically in scripts/facade/envelope.py.

The default camera is perspective. Other named cameras live under Cameras. Choose Dolly for the editable 840-frame sequence with timeline markers. The Floor spread | metres object has an animated gap property. Frame 1 is assembled, 689 is fully separated and 720 returns to normal. The exterior lights and stage remain in place. The floor lights follow their own storey parents. The static images use named cameras except the exploded view.

Day uses Coastal daylight and Lighting_Day with exposure -0.55. Night uses After sunset and Lighting_Night with exposure -0.24. The mood function in scripts/render_previews.py changes these together. Both worlds are saved. The references are in the hidden ReferenceImages collection.

## Rebuilding on this computer

Run from E:\72West in PowerShell. The command sets policy only for the new PowerShell process. Regeneration overwrites generated assets. Save manual edits under separate filenames first.

    powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\build.ps1 -Stage All

Stages also work separately. Probe tests hardware, Model regenerates the master, Previews renders the validation set and comparisons, Final writes the presentation images, Web creates the web blend and GLB and tests reimport, Check audits the existing files. Previews and Final require a master. Check expects both builds and their verification images. The installed system Python with Pillow and NumPy handles texture synthesis, comparison plates and buffer checks. All scene generation, rendering and glTF handling run through Blender's embedded Python. No network requests are needed.

The architectural JSON records the interpretation. The generator reads ground height and floor pitch directly. For coordinated changes to widths, depths and crown geometry edit the matching bay, post, side and roof definitions as well. Fixed seed 72 controls material and layout variation. GPU rendering can vary slightly between runs.

## Render times in seconds

| View | Seconds |
|---|---:|
| Day | 31.19 |
| Night | 32.46 |
| Elevation | 14.92 |
| Entrance | 14.53 |
| Facade | 12.80 |
| Front study | 3.69 |
| Perspective study | 5.11 |
| Clay | 4.00 |
| Exploded | 5.81 |
| Left | 2.42 |
| Right | 2.68 |
| Rear | 2.76 |
| Elevated | 2.65 |
| Roof | 2.69 |
| Wireframe | 10.60 |

The export, source render, reimport and verification render reached the last image 7.75 seconds after starting the web process. See reports/asset-optimization.md for geometry and texture counts. The reports describe the delivered run. Subsequent builds update the machine-readable measurements.

# 3d
