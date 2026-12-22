# Engine and turbo reference features · CAD study 17

Reference lines, circles, cylinders and one plane for the BP-4W landmarks and the TD04L-13T hybrid turbo, in vehicle millimetres (X forward, Y driver side, Z up, frame from `Master assembly 15/Source/base11.py`). Nothing here is a part model. The hybrid turbo mesh from `WRX hybrid 15` was checked, not moved and not converted to STEP.

Rebuild with `../.venv/bin/python build.py` from this folder (about 15 s, reads `Aligned points.ply` and the four earlier studies, writes only here). `--cache DIR` keeps the two scan crops between runs, `--no-step` skips CAD export.

## Files

- `lines.json` is a list of 43 `{name, points, tier}` polylines for the viewer. Circles are 48-segment polygons. Each cylinder gives an axis and two rings. Inferred coordinates are rounded to 0.1 mm, the rest to 0.01 mm.
- `step/fit`, `step/measured`, `step/inferred` hold one STEP per feature (37). `step/Engine references.step` is the same set as one assembly with a sub-assembly per tier. Lines and circles are analytic edges, cylinders are a cylindrical face plus its axis, sections are polyline wires, the deck is a planar face. Every file was re-imported and its bounding box matched the source shape to 1e-9 mm.
- `validation.json` has every number below plus per-node tables.

## Tiers

`fit` is a least-squares feature through scanned exterior surface. `measured` is a polyline of scan section medians taken from the earlier studies' tables. `inferred` has no scan surface behind it.

| Tier | Features |
| --- | --- |
| fit | Cover long, lateral and up axes, two cover crown lines, four COP tab opening circles and their row line, turbo neck datum (study 06) and its refit here, exhaust neck and intake side exterior cylinders, discharge joint cylinder and axis |
| measured | Nine valve-cover crown sections (X 415, 525, 600, 650, 735), turbine ridge trace |
| inferred | Crank axis, four bore axes, four Ø83 deck circles, deck plane, hybrid model axis |

## Validation against the aligned points

Head and cover (Engine study 06):

- The cover frame is orthonormal to 1e-9 and pitches 4.07° down toward the front, 0.63° toward the driver side.
- Lines refitted through the published crown samples are 0.03° from the cover forward axis on both sides. Raw scan crest height minus the line has a median of −0.06 mm (passenger) and +0.03 mm (driver) over 30 stations each. The driver side 10th percentile is −0.92 mm where the harness and coils hide the crest.
- At each COP tab opening the surrounding ring of 5,000 to 5,700 raw points sits −0.04 to +0.12 mm from the published tab height, and no raw points fall inside the opening. Spacing is 91.50, 90.60, 93.56 mm. The four centres scatter up to 1.14 mm about their own line, so treat a tab centre as good to about 1 mm. Circle normals use the cover up axis because tab plane normals were not published.

BP-4W lower engine (Block study 08):

- `Reference.csv` reproduces from the cover frame and its local coordinates to 0.005 mm, so the inferred features are positioned consistently. That is the only check available. No deck, bore, block wall or crank pulley surface was scanned.
- The bore pitch is an assumed 91 mm. The COP tabs average 91.89 mm apart and sit 27.5, 28.0, 27.6 and 30.2 mm forward of the assumed bore centres along the cover axis. The tabs are coil mounts, not plug centres, so this neither confirms nor refutes the bore positions.

Turbo necks (Engine study 06):

- A common-axis refit with different point selection (normal-gated, iteratively trimmed, 9,494 and 2,765 points) lands 0.012° and 0.05 to 0.08 mm from the published datum, with OD 59.32 and 61.43 mm against 59.38 and 61.56. Widening or narrowing the windows by 1 mm moves the direction 0.03 to 0.06°.
- Fitted separately, the two necks point 5.04° apart (5.25° published). The common line is a datum through two exterior arcs. It is not the shaft.

Turbo axis candidates:

- The hybrid model axis (through 597.22, 328.63, −228.01 along 0.9795, 0.0149, −0.2009) is 2.54° from the neck datum and its origin is 4.08 mm off that line. Both are exported. Neither is promoted to a shaft axis.
- An attempt to recover the shaft axis independently from the rolled centre-housing shoulder (axis of revolution from scan normals) failed. The shoulder covers 97.5° of arc over 16.6 mm and half-sample fits disagree by 19°. No feature was exported.
- The discharge joint axis is 91.88° from the hybrid axis and 94.07° from the neck datum.

Hybrid turbo registration (WRX hybrid 15):

- `Hybrid.glb` and `Hybrid scanner mm.ply` agree in bounds to 0.000 mm after frame conversion.
- 13% of the model's surface area is labelled constrained. Constrained surfaces lie within 1 mm of a raw scan point over 98% (can), 99% (centre), 95% (turbine), 93% (flange), 88% (linkage), 87% (bracket), 76% (compressor) and 62% (adapter) of their area. Inferred surfaces are within 1 mm over 0.5 to 40% and typically 2 to 20 mm away, so the tier split in the model matches the scan.
- A point-to-plane rigid refinement of raw scan points (2 mm gate, normals agreeing) onto the whole model asks for 0.08 mm and 0.06°. RMS goes from 0.52 to 0.51 mm. Turbine alone asks for 0.14 mm and 0.16°, compressor alone 0.24 mm and 0.56°. The centre housing alone is under-constrained (it can spin about its axis) and its 2.5 mm, 5.0° result is meaningless.
- No change to the registration is supported. The compressor's 0.56° is the largest hint of disagreement between housings and comes from a weakly constrained patch set.

## Limits

- The model was built from the same scans it is checked against. These numbers show internal consistency, not dimensional accuracy. Of 1,040,690 raw points in the turbo crop, 981,309 come from the first scan and 59,381 from the third, so there is no independent second view.
- Scan-to-vehicle registration uncertainty is not established by any study and is not included in any residual.
- Turbo shaft position, housing clocking, bore sizes, mating faces, and everything on the underside are unobserved. The neck and discharge diameters are exterior surfaces that may include couplers.
- The discharge joint and ridge features repeat published fits and were not refitted here.
- Crank axis, deck, and bores are a layout hypothesis. Do not use them for mounts, clearances or drilling.
