# Installed nose CAD

The STEP files use vehicle millimetres with X forward, Y toward the driver and Z up. The GLB preview uses metres and the assembly viewer’s X, Z, −Y axis order.

| File | Contents |
|---|---|
| [Nose exterior.step](Nose%20exterior.step) | Five editable cubic B-spline exterior faces for the foremost portion of the installed nose. |
| [Upper brow continuity.step](Upper%20brow%20continuity.step) | The remaining angular sector of the front region. This fit interpolates through material scan dropout on the upper driver side. |
| [Opening profiles.step](Opening%20profiles.step) | Five three-dimensional inner boundary spline edges of the fitted exterior. The sixth edge is in [Upper brow continuity profile.step](Upper%20brow%20continuity%20profile.step). |
| [Observed opening projection.dxf](Observed%20opening%20projection.dxf) | Editable 2D Y/Z polyline of the inner silhouette of the selected scan crop as viewed from the front, 360 samples in millimetres. |
| [observed opening.csv](observed%20opening.csv) | XYZ coordinates of the observed inner and outer projected extents for each angular section. |
| [Mount references.step](Mount%20references.step) | Scan-supported driver support bore contours and three upright aperture rim references. |
| [Nose exterior.glb](Nose%20exterior.glb) | Assembly preview with the five fitted patches in blue and the dropout sector in orange. |
| [lines.json](lines.json) | Preview lines for observed extents, fitted guides, continuity and mount references. |
| [surface nodes.npz](surface%20nodes.npz) | Vehicle-mm sample grids and parameters for editing or regenerating the spline fit. |

## Exterior and opening

The fit starts with the largest connected component of the [installed nose scan](../../Body%20scan%2001/Readme.txt) whose full triangles lie at X ≥ 1220 mm and Z > −610 mm. The ring contains 640,200 triangles. Each of 360 radial section planes intersects those triangles around a uniform reference center of Y 55 and Z −390 mm. The two observable section endpoints give the CSV and DXF silhouette. The CSV samples span Y −255.71 to +352.25 mm and Z −492.70 to −281.87 mm, spans of 607.96 mm and 210.83 mm. These are overall spans of the observed projection of the front crop. The X gate truncates some sightlines, and openings, radiator fit, inner returns and the minimum through-clearance require further measurement.

The model uses the foremost X at each sample in the projected ring, with radial margins of at least 2.5 mm before fairing. The profiles inherit that deliberate inset. The six faces are partitions of one cubic spline surface. They share section positions and tangents at their seams by construction. Gaps between scan samples are interpolated in the grid before fairing. The upper driver-side sector with about 21.5% missing fit nodes is a separate STEP and viewer layer. Other sectors have occasional small gaps. The surface captures the front ring, leaving the farther-aft surfaces as scan context. It does not specify wall thickness, material, a rear cut line, or a hidden return.

[validation.json](validation.json) reports coordinate error at angular stations between fitted sections. Across the five fitted faces, median absolute X deviations run from 0.032 to 0.123 mm and 95th-percentile deviations from 0.413 to 1.707 mm. Local deviations reach 13.609 mm. Rays with no matching source triangle are counted separately. This comparison reuses the reconstructed scan and depends on the chosen projection, coverage and branches of the surface that the scan resolves. The body scan’s registration extrapolates forward of the matched markers. The comparison does not establish physical manufacturing tolerances.

The [lower-lip section segments](../../Master%20assembly%2015/Lip%20sections.csv), [lower-lip crop definition](../../Master%20assembly%2015/Build/nose15/README.md) and [upper opening-band crop](../../Master%20assembly%2016/Build/body16/README.md) remain useful to inspect stations and cropped returns independently of the new spline.

## Mount references

The driver support bore references use the two strongest wall-supported bores from the [side-plate fit](../../Master%20assembly%2015/Evidence/Nose/README.md). Each is represented at both fitted face planes. These reference existing features on the support plate. Body-to-support contact and fastening geometry need physical verification.

| Feature | Vehicle X, Z center (mm) | Projected diameter (mm) |
|---|---|---|
| Driver support rear bore | 1111.76, −584.79 | 6.53 |
| Driver support forward bore | 1210.81, −575.09 | 6.50 |
| Driver upright outer aperture | 1118.04, −487.68 | 82.93 |
| Driver upright inner aperture | 1118.20, −487.21 | 82.90 |
| Passenger upright outer aperture | 1115.36, −486.53 | 82.88 |

The upright rims use specimen-specific scan fits recorded in [Master 16 fits.json](../../Master%20assembly%2016/Build/master16/fits.json), including the passenger-side outer aperture. The legacy key for that surface is `MirrorMount1`, but its coefficients come from the vehicle point cloud on the passenger side. These references do not locate a proven passenger support arm or a concealed attachment.

## Reproduction

Run `../.venv/bin/python build.py` from this directory. The script reads the registered body mesh, Master 15 coordinate transform and side-plate fit log, and the Master 16 upright fits. It reopens each STEP and checks B-rep validity plus face and edge counts. It also reopens the observed DXF and checks units, closure and coordinates.
