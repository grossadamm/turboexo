# Exhaust hardware in vehicle millimeters

Engine study 06 aligned engine points supply the local crop. Run extract_original.py, measure.py and build.py in this folder using ../.venv/bin/python. The CAD uses the rounded fitted parameters recorded in build.py. Results are local checks on the same scan acquisition. Each set of three lines in results.txt holds out every fourth sample, then each half of the length in turn. The final pair is median and 90th percentile absolute radial error in mm.

* Clamp stud exterior diameter 7.574 mm. The 4,388-point window gives held-out errors of 0.057 and 0.147 mm. Fitted only from Z −134 to −106.
* Sensor straight barrel diameter 17.648 mm. The 6,591-point window gives 0.044 and 0.173 mm from Y 241 to 257. The longer window mixes in other shapes and fails a half-length check at 1.567 mm p90.
* Plug top uses the projected hull of a planar patch inside a 0.45 mm vertical gate. The side-cylinder fit is unstable. A cap outline does not establish threads, bore size, or an insertion axis.
* V-band is a separate ruled envelope through stations 9–18 of Exhaust study 05/centerline.csv. Its circular sections and the unseen side are inferred. The flow references follow the archived path. They do not measure the internal passage.

Each cylindrical STEP is an open reference skin. Full circumference is a geometric fit from sampled arcs. Ends bound fit support and do not locate hardware ends.
