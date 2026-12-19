# Driver footwell • CAD study 17

Editable STEP surfaces in vehicle millimetres, rebuilt from the archived Footwell study 11 and 15 fits. Nothing was refitted to the raw scan except the diagonal coefficients, which Study 15 only kept in a log at 9 digits (the refit matches the log to 4e-9 relative).

Vehicle mm: `p = (scanner_mm − O) @ G` with `O`, `G` imported from `Master assembly 15/Source/base11.py`. X forward, Y toward the driver side, Z up. `G` is 2.4e-9 off orthonormal because base11 stores Y to 8 digits.

Rebuild with `../.venv/bin/python build.py` (about 4 s). It rewrites the three STEP files, `lines.json` and `validation.json`.

## Files

| File | Tier | Parts |
|---|---|---|
| `Footwell measured-fit.step` | fit, measured | `OuterPanel_supported_fit` (14 faces), `Diagonal_supported_fit` (1), `Heel_plate_top_supported_fit` (1), `Heel_bores_measured_walls` (3), `Clutch_`, `Brake_`, `Accelerator_pad_datum_plane_fit` |
| `Footwell inferred.step` | inferred | `OuterPanel_gap_infill_inferred` (107 faces), `Heel_plate_top_occluded_inferred` (2), `Heel_fourth_bore_inferred` (1) |
| `Footwell base patches.step` | fit, extrapolated outside support | `OuterPanel_base_patch_fit_extrapolated`, `Diagonal_base_patch_fit_extrapolated`: the untrimmed surfaces, for retrimming |
| `lines.json` | 48 fit, 58 measured, 134 inferred | list of `{name, points, tier}`, vehicle mm, closed loops repeat their first point |
| `validation.json` | | every number below, unrounded |

Tiers: `fit` is a parametric surface or datum fitted to scan points. `measured` is a position taken straight from scan support: a coverage edge, a bore with observed wall points, a hole-rim centre. `inferred` has no scan support.

All three STEP files read back with every face valid and the written area (22, 110 and 2 faces).

## Outer panel

One bicubic patch, 4 × 4 poles, over X −349…32, Z −536.5…−326.5. It is the Study 15 cubic `y = wall(x, z)` exactly: STEP surface against the archived polynomial differs by 1.7e-12 mm, and the `Outer panel.ply` vertices sit within 0.00004 mm of it after the scanner-to-vehicle transform.

The supported faces are that patch trimmed to the 1.5 mm grid cells where the Study 15 mesh has both triangles: 41,772 mm² against 42,520 mm² in the mesh. The difference is 614 half-covered cells and 7 cells dropped at corner-only contacts so every trim loop is simple. 14 outer loops and 31 holes are in `lines.json` as `measured`.

Held-out scan points (every fifth, same mask as Study 15, 18,769 points): normal distance median 0.057 mm, 95th percentile 0.190 mm, 99th 0.289 mm. Study 15 reported 0.058 and 0.195 against its mesh.

## Diagonal

Cubic B-spline, 41 × 36 poles, of the Study 15 strip `y = wall + brace(u, z)` with `u = (x + 0.84 z + 492) / 1.306`, over u −19.25…9.25, Z −529…−331. The spline departs from the archived function by at most 0.0084 mm (the rounded edge starts on a C1 line that a cubic spline only approximates). `Diagonal.ply` vertices are within 0.00015 mm of the function.

One trimmed face, 6,448.6 mm² against 6,499.4 mm² in the mesh (68 half cells dropped), with 4 holes. The flat part sits 33.2–35.5 mm inboard of the outer panel in Y. Held-out points (4,072): median 0.061 mm, 95th 0.226 mm, 99th 0.403 mm, the same as Study 15.

`lines.json` carries the line where the rounded edge begins and a centreline of the flat part, both `fit`, split where coverage stops.

## Boundary repairs

`OuterPanel_gap_infill_inferred` is the Study 15 `Panel infill.ply` region (gaps closed at a 31.5 mm radius) trimmed on the same bicubic patch: 16,415 mm² against 17,299 mm² in the mesh (678 half cells, 43 pinch cells, and cells already supported removed). The scan does not show that these gaps are continuous sheet. Section curves at Z −500, −450, −400, −350 and X −300, −200, −100, 0 are split into `fit` runs over supported cells and `inferred` runs over infill.

Diagonal gaps were not filled. Study 15 made no infill for it.

## Heel mounting references

From `Footwell study 11/source/heel11` (`fit.npz`, `frame.npz`, `report.json`). The transform reproduces the Study 11 README centre to 0.004 mm and its normal to 7e-5.

| | Vehicle mm |
|---|---|
| Plate centre | (−165.721, 392.736, −455.959) |
| Top normal | (0.12218, 0.00633, 0.99249), 7.03° from vehicle Z |
| Bore 1, Ø5.18, wall seen to 5.25 mm | (−234.372, 379.027, −447.420) |
| Bore 2, Ø5.31, wall seen to 4.62 mm | (−178.979, 462.180, −454.769) |
| Bore 3, Ø5.19, wall seen to 5.03 mm | (−96.550, 406.275, −464.560) |
| Bore 4, predicted | (−151.924, 323.280, −457.214) |

Bolt circle 141.53 mm, bore spacing 100.18 and 100.08 mm. Bores 1–3 are `measured`: each has 76–105 wall points and a circle-fit rms of 0.07–0.10 mm. Their STEP cylinders stop at the deepest observed wall. Bore 4 lies under hardware and is `inferred` only.

`Heel_plate_top_supported_fit` is the fitted top plane inside the R 99.134 silhouette circle, with the three bores cut and the two occluded patches removed: 29,220.9 mm². The patches (282.9 and 1,284.9 mm², at azimuth 241° and 345°) are in the inferred file, outlined from the archived `inferred.ply`. Archived fit quality, not recomputed here because the raw heel crop is not in the archive: top plane rms 0.109 mm over 108,136 points, rim rms 0.21 mm over 332°.

## Pedal datum planes

Area-weighted least-squares plane through each whole visible pad in `Footwell study 11/source/pedal11/pedals.ply`. The face is a rectangle spanning the pad along its long axis and across it.

| Pad | Centroid, vehicle mm | Normal | Long × wide, mm | Plane rms, mm | Face from vertical |
|---|---|---|---|---|---|
| Clutch | (13.87, 492.64, −356.89) | (−0.7738, −0.0516, 0.6313) | 71.1 × 47.6 | 2.89 | 39.1° |
| Brake | (20.98, 384.32, −375.61) | (−0.7961, −0.0086, 0.6052) | 69.7 × 47.8 | 2.88 | 37.2° |
| Accelerator | (35.87, 278.61, −382.63) | (−0.6410, −0.0184, 0.7673) | 131.2 × 45.3 | 3.32 | 50.1° |

The twelve accelerator rim centres from `Footwell study 15/Accelerator.csv` are in `lines.json` as two `measured` rows. They lie within 3.41 mm of the accelerator plane. P07 and P12 are the two Study 15 marked irregular.

## Limitations

- Trim edges are coverage edges, not sheet edges. They are placed on the 1.5 mm grid (0.75 mm for the diagonal) and then simplified by up to 1.1 mm (0.56 mm), so the supported and infill faces can overlap or gap by about that much along shared edges.
- The base patches extrapolate the fit across their whole rectangle. Outside the trimmed faces nothing supports them.
- Held-out residuals describe agreement with the same scan inside the Study 15 fitting masks. They say nothing about completeness, sheet thickness or accuracy against the car.
- The heel plane face runs to the R 99.13 silhouette. Study 11 measured the flat ending near r 98.8, a 0.9 mm corner round and a wall at r 99.70. The round, walls, ledge, base and upright are not in the STEP. Plate underside and attachment are unknown.
- The pedal planes average over tread relief, pad edges and, on the accelerator, lengthwise curvature. Vertex offsets run from −11.2 to +8.8 mm. They are orientation datums at the scanned pedal position, not contact faces, and say nothing about travel.
- Not built here: the Study 11 main sheet (`Footwell.step`, scanner mm, left untouched), curved strip, round member, raised detail, stem and angled parts.
