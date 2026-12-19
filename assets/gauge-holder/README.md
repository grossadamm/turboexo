# Master scan gauge holder • fit prototype

Open inspect.html in a WebGL 2 browser for the mounted assembly. The two tab presets clip foreground scan surfaces 38 mm toward the camera from the target. Other presets show the uninterrupted cockpit crop. Both exterior sides are continuous 3 mm skins with a 2.4 mm roof blend. The original inner cheeks stop flush with the sloping faces beside the screen. Corner shelves above the bolt slots meet the continuous lower sill. The hollow pockets between the inner rails and skins conceal the reinforcements. Load the nuts from inside those pockets before fitting the display. Check access on the bench, especially at the upper passenger nut where the roof has an internal relief.

mounted.glb contains the same assembly in Master 16 coordinates (metres, X/Z/−Y) plus two nominal spacer rings. The VehicleScan cockpit crop is simplified for viewing, retaining the original triangles near both steel tabs. Registration and clearance checks use the source data. Recreate the viewer with fast-simplification installed and `python mounted.py "/path/to/Master assembly 16/Master.glb"` using the matching assembly.step snapshot.

assembly.step includes the reference display, lugs and fasteners. Only holder and fascia are printable. Use P1S-ASA for the Bambu projects and sliced jobs. The separate slicer-layouts.zip contains only oriented meshes, without settings or blockers. The holder occupies 229.46 × 240 × 239.36 mm in its 45° print pose. The fascia prints face down. Physical adhesion, layer strength and support release remain untested.

## Interfaces in mm

- 4D Systems ESP32-P4-70 non-touch, 164.8 × 109.3 body, 150.72 × 94.20 active with −1.65 horizontal offset. Lug pitch 173.70 × 98.40. The flush trim and screen share four M3 × 14 button heads, 6 OD × 0.5 washers and 5.5 AF × 2.4 nuts from the earlier design.
- The original 279.48 × 192.49 roof, rails and seats in shade.step come from commit 3e76121, assets/gauge-surround, using upper_mount_revision/src/surround.core() with display_trim_flush/src/build_trim.make_base() in display coordinates, then transformed back. The one-piece shell now spans 240 mm and reaches 328 mm forward. The roof stays flat to X=303, then turns down into a closed end. The passenger-side relief stops at X=313 for the clamp. Both lower corners of the driver-facing shade are tapered for build volume. The return doubles as a flat print base. Leave the underside open for wiring and check clearance with the actual loom. The new end clears observed points by about 2.0 mm minimum, with about 4.5 mm to the clamp and 5.2 mm to the upper tube. The gap is covered, not sealed against the frame. The original display_trim.step is retained as trim-core.step for the aperture and rear locating details. This is a new mount design using that archived core. The later Mac-only shell, including its drop-on guide, was not imported.
- Outer steel tab slot estimates are 196.596 apart in 3D. Their fitted outward normals differ, so each foot has its own plane. The four steering fastener heads and inner holes are separate features. Vehicle coordinates are forward, driver side, up. The midpoint maps to hood coordinates (168, 92, −116). Compared to the earlier (158, 92, −143) position, the screen moved 20.3 mm down and 20.4 mm toward the driver along the vehicle axes. The 3.5 mm static fascia gap is approximate. The column hub can obscure the display at low viewing angles. No driver eye or wheel position has been measured.
- Each 8.5-thick mounting plate has a horizontal 9 × 6 clearance slot. The plates join the outer skins and a crosspiece below the display. Allow a 1 mm spacer at each metal tab. Verify actual bolt size, backing, socket access, flat seating and spacer thickness on the car. Never draw the two feet into alignment by tightening the bolts.
- Check sightlines, wheel and stalk travel, cables, vibration and heat before driving. The scan only captures static visible surfaces. No physical fit or load test has been performed.

## Reproduction

Use Python 3.12 with CadQuery 2.8, NumPy, SciPy, trimesh and libigl 2.6.3. Run in this directory. With saved tabs.txt, build.py rebuilds both STEP files and both installed-coordinate STLs. orient.py builds the layout ZIP. The assembly and viewer are inspection snapshots.

For a fresh measurement, run `python fit.py "/path/to/Aligned points.ply"` before building, then `python verify.py crop.npy` afterward. Source is TurboExo-scans-2026-12-18, registered points SHA-256 1e2316de3730559d267a59d1c5b842014ffaaa4f3c712be9f92d571935a0a3eb. Master assembly 16/Source/base11.py supplies the axes. fit.py estimates centers from opposing visible rim samples and robustly fits the surrounding steel. Decimal places are for replay, not scanner accuracy.

Both printable meshes are single watertight volumes. The fascia and shell have no volumetric interference. The closest of 1,251,997 nearby observed samples was about 0.35 mm from the shell at a pad. The mesh check uses winding numbers for inside/outside classification because nearest-face normals gave inconsistent signs at the edges of the crosspiece. No observed sample entered the padded screen box. This does not bound clearance to unseen surfaces or prove the installed viewing angle.

## Reinforced revision and support finish

The visor has a 6.6 mm tapered nose, an internal transverse stiffener and webs connecting the mounting pads to the inner and outer walls. Both lower side edges now extend to the build plate. The shaded opening remains clear in a 303 × 191 active-area ray grid from each archived camera center, excluding the car and wheel. See stiffness/README.md for the static comparison.

Use the Possible support marks checkbox to locate estimated contacts. Switch off the scan, screen and spacers and orbit underneath to see where to cut the branches. Dots show where sampled support centerlines come within 0.43 mm of the part along the build axis. They are neither measured defects nor a full simulation of bead width, sag or the removal process. The visibility check uses the assembled CAD without the vehicle, three archived cameras and 28 exterior directions. It cannot cover every viewing angle.

To regenerate the overlay from the matching slice, run `python check_slice.py P1S-ASA/Holder_P1S_ASA.gcode.3mf` followed by `python contacts.py holder.stl support.npy` with embreex installed. The transform assumes the saved plate position. Then rebuild the viewer as above. The large intermediate support.npy can be discarded.

## M5 P-clamp at the driver-side end

This revision replaces the centered slot. Use the exposed section of the fixed cross tube, just outside the central plate. The slot center is 12 mm inboard from the driver-side outer skin and 46.5 mm along the flat return from its lower edge. It measures 5.6 × 15.6 mm through a 9 mm reinforced section. The slot permits 10 mm of adjustment perpendicular to the tube.

The scan fit gives approximately 45 mm tube OD. The reference clamp assumes a 12 mm wide band, 1 mm steel, 0.8 mm compressed lining and 38.2 mm from tube center to ear hole along the mounting face. Nominal reach is 33.2–43.2 mm. Check that your clamp clears the surrounding structure all the way around, the ears seat flat and the holes line up without forcing the plastic. The scan has missing surfaces behind the tube. The clamp and bolt in the viewer are examples only.

Wrap the lined P-clamp around the tube. Rotate both ears together against the flat return. From outside, pass an M5 bolt through both ears and the slot. Fit a wide washer and locking nut inside the holder before installing the screen. The example uses M5 × 20, a 15 mm OD washer and 5 mm tall nut. Verify engagement and clearance with your hardware. The prior two-tab stiffness estimate excludes this attachment.

## Full-width fascia

Use this pair together. The old narrow fascia and unrecessed jambs are superseded. fullface.py retains the glass opening, returns and four fixing pads of trim-core.step. The new front is one plane across the 233 mm span, with 0.5 mm nominal clearance at each side and under the roof. Its lower edge reaches hood Z = −108.5 mm, below both lower screw corners. The original tab slots and M5 clamp are unchanged. The Full fascia detail view clips the foreground scan so both lower corners are visible.

Run `python verify_cover.py crop.npy` with the matched assembly snapshot to check the planar face, installed hardware, sampled withdrawal and scan proximity. Minimum observed clearance to the fascia was about 2.0 mm. Physical print, warping and assembly fit remain unverified.
