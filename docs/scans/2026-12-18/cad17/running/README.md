# Driver front suspension

All geometry uses vehicle millimeters from `Master assembly 15/Source/base11.py`. X is forward, Y is toward the driver side, and Z is up. The parts stay in their scanned installation positions.

| File | CAD geometry |
| --- | --- |
| [Upper arm visible bands.step](Upper%20arm%20visible%20bands.step) | Open B-spline surface strips through the visible folds on both formed branches |
| [Driver sleeve patches.step](Driver%20sleeve%20patches.step) | Two trimmed exterior cylindrical surfaces in the inboard upper-arm mounting region |
| [Driver spring fitted segment.step](Driver%20spring%20fitted%20segment.step) | Circular-wire sweep over 119 mm of spring-axis travel, or 4.50 turns |
| [Driver suspension curves.step](Driver%20suspension%20curves.step) | Upper-arm cross sections and fold traces, lower-member cross sections, sleeve arcs and local axis guides, and spring axis and wire centerline |
| [Fit report.json](Fit%20report.json) | Numeric fit and STEP round-trip results |
| [lines.json](lines.json) | Vehicle-coordinate curves with their respective evidence tiers |
| [build.py](build.py) | Editable fitting and CadQuery construction source |

## Upper arm and adjacent lower member

The starting surfaces are the original-triangle selections `UpperArm.ply` and `LowerMember.ply` under `Master assembly 15/Source/parts`. The earlier selection and its same-scan support checks are recorded in `Master assembly 15/Evidence/Arm/README.md`. Upper-arm samples cut the observed mesh in constant-Y planes. The surface strips follow the outer folds where adjacent sections overlap, leaving the original openings, occluded ends, and discontinuous areas outside the CAD patches. The editable section curves give additional observed profile detail, including runs longer than the fitted strips. Surface check distances compare 1,728 parametric samples per face to original aligned returns. The six face medians range from 0.135 to 0.186 mm and the 95th percentiles range from 0.239 to 0.892 mm. The maximum of 3.015 mm occurs on the forward middle strip. These are same-scan support distances.

The lower member remains unassigned. Constant-X traces document sampled profiles of the visible candidate without claiming part identity or continuity through the chassis. The scan does not establish the upper arm's full outboard joint, hidden walls, or sheet thickness. The passenger side was outside this reconstruction.

## Coil spring

A robust helical wire fit used the previous driver's coilover reconstruction as a seed and then fitted center, axis, pitch, phase and both radii to voxel-sampled original aligned returns. Spatial bands withheld from the fit give approximately 0.21 mm median and 0.67 mm 90th-percentile absolute point-to-wire-surface residual. The fit uses the central turns and spans 119 mm along its fitted axis. Its mean coil diameter is 72.66 mm, wire diameter 11.44 mm, and pitch 26.42 mm. The axis crosses Z = −260 mm near X = 627.65 mm and Y = 549.82 mm. This is installed spring geometry. Terminal turns, free length, spring seat contact, and damper mounting centers remain unresolved.

## Inboard sleeve patches

Original scan points contain partial exterior arcs around both upper-arm mounting locations beyond the upper arm's original crop. Constant-X sections through the raw points locate the local sleeve centers. The short sleeve surface strips take vehicle X as their axis direction, which is an explicit fitting constraint. The two local axis guides are marked inferred. Hidden bore centers, exactly coaxial hardware, and the kinematic pivot line are unresolved.

The rear sleeve has a fitted exterior diameter of 45.95 mm and a center at Y = 421.92 mm, Z = −436.95 mm. The forward sleeve has a fitted exterior diameter of 50.89 mm and a center at Y = 422.94 mm, Z = −448.98 mm. Held-out 90th-percentile radial residuals are 0.35 mm and 0.48 mm, respectively. See the fit report for the axial and angular spans. The patches are restricted to the selected exterior arcs and axial ranges. Dimensions and fits in this study are for the scanned configuration.

## Rebuild

Run `../.venv/bin/python build.py` from this directory with the original aligned returns and Master assembly 15 evidence in their existing positions. The script validates each CAD shape, exports the STEP files, then checks topology counts and bounds after Open CASCADE re-import.
