# Validation record | 72 West

## Environment

Blender 5.3.1 at E:\blender\blender.exe. Intel Core i5-12450HX with 12 logical processors, 15.7 GiB physical RAM, GeForce RTX 3050 Laptop GPU with 6,144 MiB, driver 581.86. About 54.3 GB free on E at initial probe. Blender loaded the WebP, created a PNG, exported and imported a cube, and saved background test renders under OptiX, CUDA and Eevee. Timings in hardware.json include startup effects.

Cycles used OptiX for the images. The debug log records OptiX module creation and BVH selection. Maximum sampled device totals were 98% GPU, 1,648 MiB and 70 degrees C across the interval in gpu-final.csv. These are system readings at roughly two-second intervals. The memory figure includes other applications. Blender warned about an unavailable HIP runtime and a restricted extension cache. The NVIDIA backend worked. The build redirects temporary, CUDA and OptiX paths to the project.

AgX, denoising, 10 total and 8 transmission bounces. Adaptive sampling was enabled, but the reported automatic minimum of 64 exceeded the 32-sample hero cap. Both heroes ran the full sample count. The final images are 1872 by 2048. About 1.45 GiB of system memory remained available at one check during rendering, so 4K was deferred.

## Inspected changes

| Severity | Finding | Action and verification | Residual |
|---|---|---|---|
| Critical | Reference objects shadowed camera names | Renamed the reference empties and reran all views. Building appears in both frames. | Initial empty test images were superseded. |
| High | First oblique cropped the left crown | Shortened the lens and adjusted both shifts. The full silhouette fits. | The near return is narrower than in the illustration. |
| High | Black crown backing covered top windows | Reduced backing to 2.30 m and extended the right light. Close-up shows glass below screens. | Right band heights remain approximate. |
| High | Reflected area lamps obscured office depth | Excluded direct lamp shapes from glossy and transmitted views. Ceiling strips and desks are visible. | Room and vegetation repetition remains. |
| Medium | Side partitions crossed cladding | Narrowed outer partitions and adjusted desk positions. Checked left and right views. | No full clash survey. |
| High | Elevated views showed a site gap and two views clipped crowns | Extended paving substrate, reframed the right and exploded cameras and added rear service details. Inspected refreshed views. | Distant ground plane is plain. |
| Medium | Floor spread rounded to whole metres | Kept all animation keys floating point and used delta transforms. At frame 689 the ninth level moves from 34.20 to 48.15 m. | Camera paths are editable drafts. Full playback was not rendered. |
| Medium | Initial GLB texture audit reported unloaded images | Explicitly decoded all six 256 square embedded images and checked again. No missing images remain. | Browser transparency remains untested. |

## Geometry and registration

The saved master contains 23 packed images, including the references. All mesh objects have material and UV assignments. The model uses repeated mesh parts, openwork leaf inserts and slatted sun screens. Fine fasteners, plants, ceiling and perforation patterns are simplified. It is an architectural visualization assembly with intersecting components, not a watertight fabrication solid.

landmarks.json records reference coordinates, projected coordinates and Euclidean distance for each point. On 950-pixel-high studies, 16 front landmarks average 2.83 px and seven oblique landmarks average 20.81 px. These are manually selected control points. They include roof corners, base features and front leaf centres. They measure alignment to the same concept images used for construction and cannot establish surveyed accuracy. See the pair, registration and landmark PNGs under renders/comparisons. Pass 1, 2 and 3 preserve earlier inspection renders.

## GLB round trip

Reimport into a clean Blender scene preserved the material list, all ten storey roots and child counts, roof assembly, bounds, orientation and triangle total. The GLB uses Y up with metre units. No missing UV layers, invalid Blender meshes, zero-length face normals or unparented meshes were flagged. Direct buffer checks found finite attributes, unit normals, valid indices, no degenerate or reversed triangles, no zero-area UV triangles and no repeated mesh ID at an identical world translation. This duplicate test does not detect arbitrary overlapping surfaces.

At 476 by 520, the source and imported Cycles renders differ by 0.051 per RGB channel on average on an 8-bit scale. The 99th percentile difference is 1, maximum 27. No gross visible geometry or material change was observed. The web model has bluer, flatter glass than the offline master. No browser, mobile frame rate, external validator or WebGL runtime test was performed. See roundtrip.json, glb-check.json and the web comparison PNGs.

The final Model and Check PowerShell stages ran successfully. The other stages ran as their constituent Blender and Python commands. The full All command was not timed end to end. In timings.csv the columns are view, height, sample cap and elapsed seconds. The last exploded entry is the corrected render.
