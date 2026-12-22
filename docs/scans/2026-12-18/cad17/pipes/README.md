# TurboExo intake elbow and charge pipes

The STEP files and the reference lines use vehicle millimeters with +X forward, +Y toward the driver and +Z up. The exterior shells are suitable for layout and scan comparison. Fabrication dimensions, positive clearance and joint compatibility still require physical checks.

| File | Geometry |
| --- | --- |
| `intake_elbow.step` | Outside of the existing scanned intake hose, fitted mouth contours and lip face, analytic bend, visible exit run |
| `charge_pipe_0.step` | Open external shell for the first measured charge trace, stations 6–316 |
| `charge_pipe_1.step` | Open external shell for the second measured charge trace, stations 26–526 |
| `intake_trial_225.step` | Solid 100 mm straight clearance envelope, 57.15 mm assumed ID and 5 mm assumed wall |
| `intake_trial_250.step` | Solid 100 mm straight clearance envelope, 63 mm assumed ID and 5 mm wall |
| `pipe_references.step` | Fitted axes, bend centerline, lip profiles, measured-station joint brackets and inferred trial stations |
| `lines.json` | Named, position-matched viewer lines for axes, bend intervals, sections and trial |
| `charge_stations.csv` | Source-fitted station centers, outside radii, radial fit residuals and CAD retention flags |
| `validation.json` | STEP topology, bounds, fit dimensions and reproducible clearance results |

## Existing intake

The fitted outside bend turns **45.75°** at a **53.73 mm centerline radius**. The lip to first tangent is **129.93 mm**, and the lip to the intersection of the two straight axes is **152.60 mm**. The fitted exit leg continues another **101.59 mm** beyond its tangent to the change in the scanned outer wall. The mouth-side OD is **67.39 mm** and the bend/exit OD is **67.00 mm**. The opening contour fits a **56.35 mm mean span** with **54.39–58.31 mm** variation across headings, consistent with 2.25 in nominal ID. The lip-plane normal is canted **1.34°** from the mouth-side axis.

| Reference | Vehicle XYZ (mm) |
| --- | --- |
| Lip center | (942.96, 272.24, −181.28) |
| First bend tangent | (844.22, 333.44, −239.48) |
| Virtual straight-axis intersection | (826.99, 344.12, −249.63) |
| Second bend tangent | (804.46, 341.59, −249.39) |
| Last visible fitted outer-wall section | (703.51, 330.23, −248.31) |

The mouth contours derive from the canted lip plane and harmonic profile in the prior fit. A short loft blends the outer lip to the mouth-side cylinder. A separate 12 mm radius blend ends at the first bend tangent so the fitted circular bend can remain analytic. This places the small 0.20 mm radial transition slightly upstream of its completion in the previous scan mesh. The visible arc supports roughly 120° of exit-leg circumference and the CAD completes the circle. The exit joint, turbo spigot, hidden bore and physical hose end are unresolved.

## Charge runs

| Trace | Section intervals and supported chord lengths (mm) | Successive direction changes | Candidate connection transition brackets (station mm) |
| --- | --- | --- | --- |
| 0 | 16–116, 100.0; 156–196, 40.9; 276–306, 30.4 | 14.6° and 77.4° | 26–36, 36–46, 116–126, 146–156 |
| 1 | 26–176, 149.9; 246–406, 159.0; 496–526, 29.5 | 37.7° and 78.3° | 306–316, 356–366 |

The centerline uses cubic smoothing splines through the source-fitted ring centers. Maximum displacement from retained ring centers is 1.39 mm for trace 0 and 0.97 mm for trace 1. Exterior loft sections follow the fitted radii, with normal planes based on the smoothed directions. Separate PCA axis segments recover the three supported straight portions per trace. The latest bend angles quote direction changes between those axis segments. Curvature and precise tangencies of these bends are unresolved. Stations 6, 16 and 536 of trace 1 are outside the retained CAD span. The station limits are scan-support choices; the actual pipe ends are unresolved.

The narrow fitted surfaces approach **63.5 mm OD** in a few regions. The broader fitted features are typically **72–76 mm OD** and their material is unresolved. Candidate brackets locate changes between broad and narrow fits to the scan. Individual coupler length, clamp width, clamp count and attachment details are unverified. The shells follow observed outside sections and have open ends. The trace labels preserve source identifiers without assigning hot or cold side.

## Extension clearance

The comparison uses the **existing hose axis pointing outward** from the fitted lip. The two trial STEP files are cylinders representing a 100 mm straight occupied envelope. At stations **30–60 mm** the closest vertex on the prior aligned charge mesh is **26.13 mm** from this axis at station **50.70 mm**. The nearest vertex from a tessellation of the new CAD charge surfaces is **26.23 mm** at station **50.63 mm**.

| Trial assumption | Outer radius | Minimum radial clearance to prior charge mesh (new CAD mesh) | Registered points inside | Inside points within 2.5 mm of prior charge-mesh vertices |
| --- | ---: | ---: | ---: | ---: |
| 2.25 in ID, assumed 5 mm wall | 33.575 mm | −7.45 mm (−7.35 mm) | 8,447 | 6,802 |
| 63 mm ID, 5 mm wall | 36.50 mm | −10.37 mm (−10.27 mm) | 11,410 | 9,701 |

The two straight envelopes overlap the existing charge-pipe region in the scan. The signed radial clearance is the distance from the trial axis minus the trial radius. It is sensitive to placement and scan coverage. The 2.25 in wall thickness is a trial assumption. Coupler engagement, hose deformation, thermal movement, earlier bend configurations and the resulting installation fit remain unresolved. The earlier clocking sweep and the distinction between adding to the open hose and replacing it at the turbo are documented in the engine study. [Engine study 06 clearance and joiner notes](../../Engine%20study%2006/intake06/README.md)

## Source and validation

Run `../.venv/bin/python build.py` from this directory with CadQuery, NumPy, SciPy, trimesh and the original study folders present. Edit `parameters.json` to change the CAD fit spans, smoothing, section references or clearance scenarios. The script reads the intake fit arrays, charge station CSVs and the registered engine crop. The same vehicle datum is applied to the raw clearance samples and prior charge mesh. [Scan study 04 measurements](../../Scan%20study%2004/Measurements) · [Engine study 06 sources](../../Engine%20study%2006/source)

All six STEP files passed Open Cascade validity checks before export and after reload, with matching face, edge and solid counts. Each exported charge shell passes through its CAD input circle sections to within 0.000001 mm. That check measures CAD round-trip precision. The source circle residuals, overlapping sampling windows, surface occlusion and centerline smoothing govern scan fidelity.
