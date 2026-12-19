# TurboExo · CAD inspection 17b · 18 December 2026

Open **Inspect.html** locally in a desktop browser. The 140-layer Master assembly 17 payload is embedded unchanged. The interactive copy adds CAD tools, 496 reference curves and 75 selectable STEP files. Keep the folder together for local download links. Vehicle mm use +X forward, +Y toward the driver, +Z up. No dimensions come from photos.

## Inspect and measure

1. Select a vehicle view or a scan detail. In **Inspection**, choose a CAD reference group. Try **dash → Head pitch 1–2 → Ends** for the 99.07 mm measured distance. A feature selection brightens that curve. Ends gives the chord between endpoints, including on curved paths.
2. Turn on **Measure** and pick two mesh surfaces or displayed line samples. **CSV** downloads the session history, including XYZ endpoints and deltas. Clear removes the current pair. Reference curves draw through surfaces and snap within nine screen pixels. Turn them off to pick triangles alone. Raw point clouds are display only. Distances between displayed triangles depend on tessellation.
3. Choose a **STEP preview** and use **Solo CAD** to hide the master geometry. Frame centers the current preview or group. Curve-only STEP files have download links and their group references appear in the reference selector. Reset restores the assembly. Return Explode to zero before measuring.
4. Choose X, Y or Z and enter a station in mm, then **DXF**. The export cuts visible triangles into line segments by layer in YZ, XZ or XY coordinates respectively. It omits point clouds and annotation lines. The dash folder also includes five prepared sections at X −220 through −140. Open edges may reflect missing samples.
5. Scan controls the master scan, crops, reference layers and measured curves. Fit includes constrained geometry. The inference switch includes guides, estimates and trials. Mixed CAD previews require all three. The viewer’s Proximity mode applies to the original master meshes only.

## CAD files and evidence

Import **Assembly/fit.step** for 37 fitted sources, **Assembly/measured.step** for 10 direct engine reference traces, and **Assembly/inferred.step** separately for 23 extrapolations and alternatives. These are compounds in the same coordinates. Inferred includes competing hose trials and untrimmed panel patches, so never treat the compound as one physical installation. Five mixed files stay separate. Three combine existing references, and floor/ contains the full Study 11 floor and curved strip converted from scanner mm. Only 69.64% of the main floor passed its original proximity test.

Register.csv lists the master and CAD entries. Master distance columns describe proximity to points. Selected CAD checks use the distinct metrics named in each row. Blank cells have no comparable statistic. For source details see each folder's README and numeric reports.

- **dash** retains individual head normals and the nonrectangular pattern. Use jacket sections for the opening. The head-center plane crosses the column axis near X −212. The +3 mm curves are trial allowances only.
- **pipes** covers the intake lip, bend, two charge traces and two straight extension trials. The interference results apply only to straight extensions along the installed mouth axis.
- **hardware** corrects the superseded plug face and adds both bungs, the plug flange, two sensor barrels, stud, and separate inferred backs and hexes. **engine** checks the BP-4W and reclocked TD04L-13T. There is no verified shaft axis or hidden gas passage.
- **running** covers the visible upper-arm folds, exterior sleeve arcs and spring segment. No pivot bores were inferred from sleeve diameters.
- **body** covers exterior faces and projected opening profiles. Inspect local deviations before relying on clearance.
- **footwell** includes fitted sheet patches, pedal orientation planes and three measured heel bores. Scan support boundaries are not physical trim lines. The fourth bore is hidden. **floor** documents the main sheet transform.

## Rebuild and verification

Keep this directory beside the original studies. Python 3.12 dependencies are in requirements.txt. Component build scripts use their own directories as working directories. The viewer also requires Master assembly 17/Build/node_modules and master17 smoke assets. After component builds run these from CAD study 17.

    .venv/bin/python build.py
    .venv/bin/python assemble.py
    .venv/bin/python viewer/test.py
    .venv/bin/python verify.py

The Node smoke test loads actual assembly geometry with a stub renderer and DOM. It exercises controls, reference measurements, STEP previews, visibility and DXF export, then reopens the section with ezdxf. It does not check browser rendering. Assembly/check.json records membership and topology. audit.txt records the source payload hash. Fit residuals describe agreement with scans, not manufacturing tolerances.
