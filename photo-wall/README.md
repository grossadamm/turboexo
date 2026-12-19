# Exhaust walls from photos and scans

Open Inspect.html offline. Photo 3077 opens the new close-up. Photo 3078, Photo 3076, Photo 3081 and Photo 3080 provide other fixed cameras. Drag the slider between the original and rendered model. Side shield toggles the new wall and top return. Evidence colors directly supported areas teal and interpolated areas amber. Infill hides or reveals those interpolations. Corridor restores free orbit. The overlay has no depth mask for objects outside this model, so wiring and the dipstick may appear behind the wall as opacity increases.

PhotoCorridor.glb includes the previous flex-wall assembly and the additional side panel. Shield.glb contains only the new panel. Both use vehicle X,Z,−Y in metres. These are separate studies. Check for overlap with other cockpit surfaces before combining with a full-car model.

## Photo registration

Manual associations in views.py use a 900 × 675 reference image. The scanner targets in the common marker framework are transformed to vehicle millimetres with the same O and G as the exhaust study. A centered pinhole model fits the camera rotation, translation and focal length to 10 targets in IMG_3081 and 9 in IMG_3080. Maximum in-fit errors are 2.12 and 2.59 pixels respectively. No lens distortion is fitted. The scan has not been moved.

Three additional stickers on the side covering were excluded from camera fitting. Closest-ray midpoints in vehicle XYZ mm and comparison with the recovered skin follow. The signed difference is model Y minus triangulated Y at fixed X and Y+Z. This is a cross-section check, not point-to-surface distance or a fabrication tolerance.

| IMG_3081 pixel | IMG_3080 pixel | XYZ mm | Ray gap mm | Y difference mm |
|---|---|---|---:|---:|
| 635,248 | 571,209 | 351.89, 351.18, −127.15 | 0.66 | −1.39 |
| 739,383 | 619,371 | 419.71, 366.65, −137.48 | 0.72 | 1.10 |
| 888,502 | 703,531 | 489.71, 384.44, −123.55 | 0.08 | 2.52 |

The small foil patch on the rear panel is an approximate outline traced in IMG_3081 and projected onto the previous wall. No change to the underlying firewall geometry was made. IMG_3077 and IMG_3079 help distinguish paint, foil edges and occlusion. A foil edge does not establish a metal seam.

## Side panel

The aligned scan supplies 660,234 candidate points selected by location, orientation and distance to a rough profile. The lower corner is cropped where coverage falls away. The fit uses X and Y+Z coordinates so one sheet can follow the upright and the rolled top. A local median residual is smoothed at several scales. Every seventh 5 mm tile is excluded from fitting. On 65,103 test samples within the mesh the median absolute Y error is 0.037 mm and P95 is 0.227 mm. Selection and nearby samples share the same registration.

A triangle needs three of its 15 nearest returns within 2.5 mm with normal dot product above 0.88. About 346.5 of 465.3 cm² meets this test. The rest is a layout estimate. Scan mode displays every third selected side sample along with the previous local crops. The hardware check samples vertices, edge midpoints and face centers in the shared domain. It cannot certify physical clearance. The ends of the panel are study limits. The covered substrate, hidden joint, shield spacing and lower flex route remain unresolved.

## Rebuild on Fleet

Run from this directory with the transferred snapshot and sibling studies available.

    export OPENBLAS_NUM_THREADS=1
    python_bin=$HOME/Documents/TurboExo-work-2026-12-18/.venv/bin/python
    "$python_bin" full.py
    "$python_bin" railcrop.py
    "$python_bin" size.py
    "$python_bin" anglecrop.py
    "$python_bin" corner.py
    "$python_bin" revised_corner.py
    bash run.sh
    "$python_bin" check.py

The browser check in test.cjs uses playwright-core and Chromium. It exercises all fourteen cameras, five JPEGs, the opacity slider and nine layer switches.

## Green fold beside the foil

The supplied screenshot matches IMG_3077. The viewer uses the full JPEG. The Green fold button orbits around the strip. The checkbox toggles the three new surfaces, shown violet in Evidence. Infill controls the earlier interpolated panels independently. The exhaust starts hidden in this close-up.

IMG_3076 uses eight scanner targets. IMG_3077 uses two framework targets plus five correspondences shared with IMG_3076 and IMG_3081. The joint fit in rib.py constrains the inset and foil landmarks to approximate scan depths. All seven close-up residuals are below 1.2 pixels at 900 × 675. They are in-fit errors. As a separate check, the lower mark at (461,527) on IMG_3077 projects to (260.58,321.52) on IMG_3081, about 1.6 pixels from the manually identified (261,320). The mark was excluded from fitting. Its physical identity is unknown.

Two front-face targets and the traced crease constrain the raised strip. The estimated face is X ≈ 258.39 + 0.1073 (Z + 120) mm. At Z −120 the face sits about 21 mm forward of the scan-fitted inset. The assumption of a planar face, its width, end crops and the return to the panel are approximate. The scan does not resolve a continuous weld or the thickness. Each of the three seams shares 110 positions in the exported model. GreenFace, GreenFold and GreenReturn are included in PhotoCorridor.glb. Shield.glb remains the separate gold side panel.

## Sheet and square rail

Photo 3077 opens at the marked close-up. Use Photo 3078 for the wider view, Cross rail to orbit the extension and Sheet & rail to hide it. Green wall controls the whole group. GreenWall.glb contains the seven green layers including the previous upright. PhotoCorridor.glb contains the entire scene. The new pieces are GreenSheet, GreenTube, GreenLip and GreenJoin. In Evidence they are violet for photo-based estimates. The projected model lacks the foreground hoses, so use the slider to check the underlying image.

The rail extends about 133 mm toward the center of the vehicle. The outer profile is 16 mm square measured perpendicular to its axis. The model omits tube wall thickness, corner radii, weld bead and hidden internal detail. The study cut at vehicle Y 46 mm is open. The join to the upright is estimated. The end perimeter shares all 15 edges with the modeled joint. The sheet and upright return share 80 edges.

The IMG_3078 camera uses six Revo targets. Three approximate edges were traced in each of IMG_3076, 3077 and 3078 at 900 × 675. The upper back trace is assumed to be the rear corner where the sheet meets the tube. Reflections, occlusion and any overlap of the sheet can bias this assumption. Each candidate uses the same three transverse stations per trace, camera poses and soft position and orientation constraints. A nearby strip of 647 aligned samples informed the local slope and position. It does not identify the tube. No scan directly establishes its full section.

Sizes.csv gives RMS perpendicular pixel distances to the traced lines and separate tests omitting each camera from the rail fit. The lowest combined errors are 6.025 pixels for 16 mm and 6.030 pixels for 15.875 mm (5/8 inch). The 19.05 mm profile scores 7.421 pixels and fares better on the omitted 3076 view. These differences cannot establish stock size. Use the model for layout only.

## Optional rail corner

Choose Rail corner, then Photo 3078 to compare the violet extension with the original yellow guides. Inferred bend + upright is off at startup. The geometry is stored separately in corner/RailCorner.glb and embedded in the viewer. The base GLB remains unchanged. See corner/README.md for the assumed depth and section. The master viewer includes a separate straight comparison.

## Revised guide on Photo 3078

Selecting Photo 3078 activates the optional violet route. The Guide selector switches between the latest sketch (17.1° lower line) and first sketch (10.05°). The 3077 startup view still leaves both off. The latest branch matches all 15 edges of the open rail. It is a projection from a single view under the same assumed depth plane. This gives a comparison, not evidence for an actual attachment.

The new screenshot was aligned to the original IMG_3078 with a similarity transform using 2,909 matching image features retained as inliers. Pixel endpoints at 900 × 675 are in revised_corner.py. Master 23 includes the revised and first sketches as separate alternatives to the straight trial.
