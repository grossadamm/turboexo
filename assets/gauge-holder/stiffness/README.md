# Static stiffness estimate

This historical comparison covers the two-tab version before the M5 clamp slot was added. The tube clamp and its stiffness have not been modeled.

A 10 N downward patch load near the center of the driver-facing lip gave 1.293 mm of movement on the original holder and 0.866 mm on the updated one. A second mesh gave 1.156 and 0.805 mm. Both suggest about a third less movement there. The comparison uses the load-weighted average in the direction of the applied force.

| Separate 10 N cases, nominal 4 mm tetrahedra | Original mm | Revised mm |
|---|---:|---:|
| Driver lip down | 1.293 | 0.866 |
| Forward cap down | 0.443 | 0.426 |
| Forward passenger corner down | 0.403 | 0.367 |
| Four display seats down, 10 N total | 0.0446 | 0.0448 |
| Four display seats inward, 10 N total | 0.0974 | 0.0974 |

The screen seat stiffness is effectively unchanged. Small differences at the forward end are uncertain. The analysis assumes solid isotropic material at E = 1,800 MPa and Poisson ratio 0.35 with both 14 mm diameter tab footprints rigidly fixed. It uses first-order tetrahedra and small displacements. The mesh comparison checks trends only. No material testing, failure analysis, printed infill, layer adhesion, hot creep, vibration, fastener slip, tab compliance, wiring, screen mass or fascia stiffness is represented. The nominal 12 mm diameter spacers shown in the viewer have a smaller footprint than this idealized restraint. Actual flex can be higher.

Reproduce here with Gmsh, NumPy, SciPy, scikit-fem and PyPardiso. Repeat with size 6 for the coarser mesh.

```sh
sha256sum -c inputs.sha256
python mesh.py baseline.step before.npz --size 4
python mesh.py reinforced-before-slot.step after.npz --size 4
python solve.py before.npz --order 1 > before.log
python solve.py after.npz --order 1 > after.log
python compare.py before.log after.log
```
