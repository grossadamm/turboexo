# Behind the flex

Open Inspect.html offline. Inside and Behind flex show the new section with evidence coloring. Toggle Wall infill to reveal the unmeasured spans. Clamp and Bungs isolate the hardware. Scan overlays the original local returns for enabled groups. The cockpit side and engine side are combined into one layout sheet, with no thickness or heat shield offset.

Corridor.glb includes the corrected exhaust and wall crop. Footwell.glb is the wall crop alone. Both use vehicle X,Z,−Y metres. JoinedScanner.ply is the connected sheet in scanner millimetres. PanelVehicle.ply is just the new patch in vehicle XYZ millimetres. Do not overlay these surfaces on the earlier return or firewall. The local patch replaces the top five toe intervals through column 119 of Footwell 11. It shares the B row −6 and W column boundary at the tunnel. The tunnel edge was subdivided to match the added shelf stations. The joined crop has one connected component, consistent winding, Euler characteristic 1 and at most two faces per edge. Outer crop limits are open.

## Scan checks

The original aligned cloud resolves a recessed strip along the tunnel and a rise approximately 24.84° from vertical above a short shelf around Z −338 mm. Interpolation between them uses a shaped transition. Above the cockpit returns it blends toward the previously measured upper faces. In particular the broad center behind the flex is a hypothesis. The lower flex is still an estimated envelope. No physical clearance is established.

A face needs three nearby returns within 2.5 mm with matching normal dot product above 0.90 among the nearest 18 samples. Of 58,734 mm² of new panel, 20,219 mm² passes. The earlier toe and tunnel context is shown separately. Proximity alone cannot establish sheet identity.

One in seven 4 mm grid tiles was reserved from local fitting. Errors below are absolute X discrepancies on the same selected test points inside both the original Hot side 11 return and new triangles. The selection uses location, face direction and proximity to the candidate profiles. These tests measure agreement with selected surfaces in one scan registration. They cannot validate the unseen continuation.

| Region | Common points | Old median / P95 mm | New median / P95 mm |
|---|---:|---:|---:|
| Recessed strip | 940 | 21.17 / 32.23 | 0.08 / 0.87 |
| Sloped face | 540 | 6.40 / 7.45 | 0.06 / 0.22 |

The hardware checks in joins.txt use the final GLB. The stud sleeve overlaps the shaft and band. The hidden clamp channel was adjusted to meet 192 adapter shoulder vertices with about 0.42 mm³ of overlap. The four pipe joints each share 96 vertices. The cap pairs meet within 0.001 mm along their axis. Each sensor seat ray crosses the bend. These are assembled meshes with intentional overlaps, unsuitable as a single manufacturing solid. See Clamp.md and Sensor.md for the distinction between measured and inferred geometry.

## Reproduce on Fleet

Run from this directory with the snapshot installed. The first step creates the aligned crop.

    export OPENBLAS_NUM_THREADS=1
    python_bin=$HOME/Documents/TurboExo-work-2026-12-18/.venv/bin/python
    "$python_bin" ../wall-study/crop.py
    "$python_bin" fit.py
    "$python_bin" clamp.py
    "$python_bin" sensor.py
    bash run.sh
    "$python_bin" validate.py > joins.txt
