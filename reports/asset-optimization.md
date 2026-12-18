# Web asset | measured trade-offs

The optimized scene retains ten independent storey roots plus a separate roof. It omits the site and offline bevel modifiers. It uses fewer rail slats and vein segments, simplified seating, sparse fit-outs and material batches by floor. Repeated leaf assemblies share mesh data. No external decoder or texture fetch is required by the GLB.

| Saved asset | Master | Web |
|---|---:|---:|
| Bytes | 66,092,547 | 721,160 |
| Objects | 615 | 177 |
| Mesh objects | 539 | 155 |
| Distinct mesh data | 232 | 102 |
| Vertices counting instances | 257,284 | 42,972 |
| Triangles counting instances | 408,524 | 66,960 |
| Build and save seconds | 4.26 | 0.83 |

Master counts precede modifier evaluation. Evaluated geometry has 460,564 vertices and 815,084 triangles. Material generation defines 22 surfaces including variants. The GLB uses 18. The offline library uses seven families with three maps each. The 21 textures are 1024 or 2048 square and total about 192 MiB at RGBA8 before mipmaps, excluding two packed references. Web generation writes seven 256 square color maps, about 1.75 MiB. The road is excluded from export, leaving six embedded images, about 1.5 MiB decoded before mipmaps. These are estimates, independent of driver allocation.

Metallicity, lighting emission and opacity use constants per material. Master roughness and tangent-space normals use non-color data. Color maps use sRGB. UVs use local metric projection, shared and repeating rather than unique lightmap atlases. Cycles provides occlusion. There is no separate AO, opacity or emissive bitmap. Web roughness is constant, the blue glass uses alpha blending and the interior relies on emissive strips and viewer lighting. Transparency order and tone mapping will depend on the viewer.

The first export used 327 mesh objects. Batching reduced this to 155, at the cost of less mesh reuse. Final GLB size is 2,864,980 bytes. Its 102 stored mesh primitives contain 38,080 triangles and 73,824 vertex records including UV and normal splits. Mesh reuse yields 66,960 displayed triangles. Neither primitive count nor object count is a measured browser draw-call count. A single GLB meets the size target. No additional LOD or lossy mesh compression was needed.
