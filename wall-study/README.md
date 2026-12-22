# Exhaust-side wall recovery

Open Inspect.html offline. Wall and Profile isolate the new geometry. Previous plane swaps the new faces for the Hot side 11 firewall. Scan displays 184,094 nearby points including unrelated objects. The optional Estimates control adds the earlier inferred footwell and return. The orange flex is an estimated envelope whenever exhaust is visible.

Walls.glb contains only FirewallFold and Inset in vehicle X,Z,−Y metres. The individual PLY files use scanner millimetres. Substitute for the old Firewall layer in a comparison copy. Keep the Footwell 11 cockpit sheets. There is no measured join between the new surfaces, or from them to the toe board. Mesh edges and holes mark coverage. No sheet thickness is assigned.

## Evidence

The engine-facing patch covers 93.2 cm². Local planes over Z −144 to −108 and −94 to −74 mm intersect at Z −99.64 mm at Y 300. Their XZ directions differ by 19.45°. This describes the scanned exterior including any covering. The smaller patch covers 11.2 cm², with roughly 39 mm less X near Z −120 compared with the main face at Y 300. It occupies a different Y range. This offset does not measure a cavity or insulation thickness.

IMG_3077 shows a vertical seam beside the covered region. IMG_3081 shows the wiring, covering and flex together. IMG_3086 and 3087 show the area through the frame. The photos do not uniquely align that seam to a mesh edge. Overlaps in the foil do not establish separate sheet edges.

## Validation

Using the original aligned cloud, select forward-facing samples near each candidate surface. Reserve every fifth selected point before fitting. Estimate X on a 1 mm YZ grid using robust local planes, reject sparse or inconsistent neighborhoods and remove isolated fragments. Compare triangle-interpolated X to held-out X. Of 14,472 held-out main samples, 14,421 fall inside the mesh. Of 142 inset samples, 134 fall inside. The inset has weaker coverage and a wider search radius.

On 11,221 held-out points inside both old and new firewall triangles the median absolute X error drops from 0.157 to 0.035 mm and P95 from 1.566 to 0.113 mm. These are local interpolation errors within one scan registration. Neighboring returns are correlated. The selection windows favor panel-like points. No independent accuracy or exhaust clearance is established.

To rebuild from this directory on Fleet run the following with the snapshot and sibling exhaust-detail folder present.

    OPENBLAS_NUM_THREADS=1 ~/Documents/TurboExo-work-2026-12-18/.venv/bin/python crop.py
    bash run.sh
