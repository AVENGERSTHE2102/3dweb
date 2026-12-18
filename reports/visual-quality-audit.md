# 72 West | Visual quality audit

## Baseline

I inspected the saved Cycles day, night, elevation, entrance and facade images against both supplied WebP concepts. The lighting, reflection environment and repetition behind the glass were the largest constraints. The flatness and empty horizon were already in the final PNGs. Changing viewport shading would leave them unchanged.

| Feature | V1 observation | Revision and visual test |
|---|---|---|
| Proportions and composition | The front silhouette, level rhythm and three distinct roof heights read well. In the angled view the left return and curtain wall needed clearer separation. | Retained ground level, nine office levels and crowns. Shifted the level camera and changed the oblique lens from 42.1 to 47.65 mm. Compared verticals and margins against both concepts. |
| Frame depth | Cladding, slats and glass occupied too similar a plane. Thin trims disappeared. | Outer panes move from 440 to 632 mm behind the datum, with jamb liners, pressure caps, sill highlights and bands projecting roughly 475 mm in front. Central panes sit behind the outermost piers with recessed glazed returns. Reduced main mullion widths and added snap caps. |
| Metal and emblem | Smooth navy cladding, thick white ribs and uninterrupted top slab distracted from the leaf screens. | Added shadow joints, finer relief to fins and rails, cap metal over the slab, thinner branching veins, and layered edge details. Inspected the upper screen and small plaques at a closer angle. |
| Glass and reflection | In V1 the environment contributed almost no recognizable detail. Offices resembled a repeated display behind a dark filter. | Solid 24 mm panes use full Principled transmission, IOR 1.52, variable neutral cool tints, roughness and a dielectric coating. Low-frequency bump slightly breaks the reflected lines. A transparent shadow-ray approximation avoids black interiors. The opposing street, trees and HDR sky supply reflected light. This is an optical approximation to a coated unit. |
| Material character | Similar highlights on most metals, overly orange millwork, smooth asphalt and uniformly dull paving. | Layered metric noise over albedo, roughness and tangent normals. Brushed trim, anodized panels, warm brass, fine fabric, toned walnut, polished stone, concrete and aggregate use distinct responses. Asphalt has broad roughness changes and finer grain. |
| Office depth | Similar bright straight strips, blank walls and repeated screens dominated the upper storeys. | Varied strip spacing, downlights, ceiling grid, shades, carpet, casework, plants, chair arms, monitors, meeting groups and warm light levels. Viewed from both sides of the curtain wall. |
| Street and entry | Broad blank back walls and identical spike plants made the retail level look vacant. Sparse trees exposed a hard horizon. | Added illuminated shelving, loose objects, slim screens, reception pendants, metal trims, planted display counters and lit risers. Rebuilt foliage with linked folded-leaf clusters, stems and branch geometry. |
| Exposure | V1 day and dusk had similar uniform fill. The dark side lacked wall washing and the sidewalk lacked contrast. | Separate procedural floating-point panoramas, layered cloud radiance and horizon warmth, indirect ceiling fill and side uplights. AgX with medium-high contrast. No bloom or photographic background. |

## Bounded visual studies

The numbered PNGs in renders/v2/studies document the visual decisions. Each iteration used Cycles and the same reference pair. The front study informs the geometry. The perspective study informs the light, depth and color.

1. **Atmosphere and glass.** The first three renders gained visible sky color and warmer offices, but a pale band crossed the lower floors. The glass detail made the missing opposite street obvious. I added street and tree geometry, reduced sky fill and deepened the facade.
2. **Depth and reflection context.** The slats projected more convincingly and the glass showed a skyline, but foreground trees cut across the tower. The lobby was still dominated by orange timber. I moved the opposite trees behind the hero position, changed the timber response and rebuilt visible furnishings and planting.
3. **Interior and material detail.** The entry acquired depth and variation. The first front view exposed a dark cutoff at the lower frame, a blank strip behind the trees and overlarge distant foliage. The upper fascia also exposed pale concrete. I adjusted the front camera, reduced background leaf scale, added slab covers and revised side lighting.
4. **Return and crown.** The close-up showed darker trim across the top light and better fin definition. The adjusted front clip plane now admitted the opposite trees, obscuring the lobby. Side apertures were too dark. I moved the tree row farther across the street, refined camera clipping and added localized floor lighting.
5. **Light balance.** The front was clear again and the side apertures glowed. The hedge light at left produced a local hotspot and the front horizon was still partly empty. I lowered the light output, filled the far planting, added lobby return lighting and adjusted the foreground.
6. **Final preview.** I reviewed the two heroes, elevation, entrance and both close-ups. The tower remains unobstructed and the glass retains reflected color and legible furniture. I selected this version for the 2K set. The final render uses the same scene with a higher sample limit.

## Limits

The oblique concept still shows a deeper left return, stronger low sunset, more irregular foliage, brighter glazing at some upper levels and denser interior silhouettes. The interpretation keeps common structural datums. The right spandrels therefore do not align exactly with every illustrated row. The furniture, shelf styling and planting remain procedural and repeat in places. Sky radiance and surrounding buildings are invented for reflections. The rear, roof, floor layouts and site are illustrative. No survey or location-specific lighting study was available.

The project is an editable CGI interpretation. Visual realism should be judged from the final images and the two comparison plates. The photographic credibility of the streetscape and interior dressing remains the main opportunity for further development.

## Delivery and reproduction

I reviewed the six full-output views and both comparison plates after the preview iterations. The blue-hour frame shows a clearer distinction between metal returns, warm recessed office bays and cooler reflected sky. The daylight glazing has a stronger reflection band at lower levels. The right glass detail reveals the interior partitions and meeting furniture. At close range the furniture remains simpler than the architectural shell.

The V2 master is blender/72west-master-v2.blend. The initial camera is perspective with the After sunset world. The mood function in scripts/v2/lighting/studio.py switches the two light collections, world and exposure together. All ten floor roots and roof remain editable. Frame 1 is assembled, frame 689 separated and frame 720 reassembled. The saved scene was reopened with Blender 5.3.1. It has 25 packed images including two generated EXR skies, two references and 21 material maps. The front camera uses a near clip plane beyond the opposite street trees. Its clipping distance should be reduced before moving that particular camera closer.

From E:\72West run the following commands with the existing system Python, Pillow, NumPy and Blender installation.

    powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\build-v2.ps1 -Stage Preview
    powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\build-v2.ps1 -Stage Final
    powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\build-v2.ps1 -Stage Web

Final saves the master, renders all six views, lays out the plates and reopens the file for checks. Verify and Plates are also available independently. The V2 generator reads the existing architectural specification and V1 map library. Keep the original project folders. Versioned outputs are overwritten on regeneration, so save manual edits separately. The six historical study sets are retained as images. Preview uses the current design rather than recreating historical code revisions.

The final images were rendered with Cycles OptiX, denoising, adaptive sampling and a 48-sample cap. The two hero images are 1872 by 2048. Final render calls took 45.65 seconds for night, 37.97 for day, 47.77 for the facade, 52.65 for the glass, 39.14 for the entrance and 39.14 for the front study. See reports/timings-v2.csv for individual measurements.

## Approved web derivative

After design approval I generated blender/72west-web-v2.blend and exports/72west-v2.glb separately. The building-only GLB retains the revised projecting bands, leaf motifs, floor controls through the parent hierarchy and some lobby and office dressing. It uses material batches, simplified furniture and rails, reduced plant geometry, constant roughness, blended glass and a restrained emissive approximation to interior light. It omits the site's trees, procedural sky, stage and camera rig. Its glass reflects less and its warm lighting is more uniform. A viewer should supply environment lighting.

The GLB is 5,493,360 bytes. I kept the added facade and lobby detail despite exceeding the earlier nominal target. Clean-scene import preserved the floor roots, dimensions, 108,040 triangles and material assignments. The source and imported Cycles verification images differed by 0.142 per RGB channel on average on an 8-bit scale. In the buffer check there were no degenerate triangles, inverted faces, zero-area UV triangles or duplicate mesh placements detected. These are interchange checks only. I did not test a browser or build a website.
