# TurboExo • P1S ASA

Use both files from this revision together. The full-width fascia requires the recessed holder. The original four M3 × 14 screws, washers and nuts are retained.
Use one plate at a time on a Bambu Lab P1S with a standard 0.4 mm nozzle and textured PEI. The two files ending in .gcode.3mf are sliced jobs. The matching .3mf files are editable Bambu Studio projects. The larger part is a single shell. The other is the removable fascia. No scan geometry, hardware or display goes to the printer.

- Open the sliced file in Bambu Studio and confirm the printer, nozzle, plate and ASA mapping before sending. Check the actual loaded tray and pressure advance profile **K 0.040** on the printer. No AMS slot is assumed. K is separate from the filament preset.
- Both plates use the repository ASA calibration of 265 °C nozzle, 100 °C bed, 0.9975 flow ratio, 8.8 mm³/s limit, 10–35% normal cooling after three layers and no auxiliary fan. Layer height is 0.16 mm with 0.20 mm first layer, four walls and 15% gyroid.
- Keep the saved position and orientation. The shell stands at 45° on the new rear panel with a 4 mm brim. The fascia prints cosmetic side down with a 6 mm brim and no supports. Changing orientation, arranging or changing profiles invalidates the path checks. Check bed adhesion through the first layers.
- Let the plate cool. Remove supports and brim before inserting the display. Clear all four nut entrances, screw passages and two vehicle seats. Bench-fit the screen and fascia without loading the glass. Use the 1 mm nominal spacers at the tabs and confirm clamp, loom, steering and sightline clearances on the car.
- Sliced offline in Bambu Studio 02.09.02.65. The headless slicer did not render preview images. The packages include CAD thumbnails and the P1S model code from the installed machine definition. The embedded G-code is unchanged and its checksum was verified. Physical fit, shrinkage and printer operation remain untested.

## Slice checks

The holder estimates 30 h 5 min and 601.30 g. The fascia estimates 1 h 9 min and 23.72 g. Both slices returned success without plate warnings. The holder uses bed-only slim trees with 0.16 mm top spacing and 0.5 mm XY clearance. Nine support blockers protect the hardware and visible edges. The last two internal ribs connect the driver-side lower seat and rail to existing material during the build.

The sampled holder extrusion paths remained inside the plate and outside the exclusion area and startup purge line. Approximately 2.91 million support centerline samples at up to 0.25 mm intervals were transformed back into CAD coordinates. None entered the checked four bore, four nut and three slot regions. A raster check for unsupported starts found no disconnected model islands of five pixels or more at 0.2 mm per pixel using the previous layer and nearby support interfaces. These checks do not guarantee bridging quality, adhesion or easy support removal.

## Finish and fit

The full side returns start on the plate. Remove their brim carefully. The fascia gets the textured PEI finish. The sampled support paths showed no predicted contacts on the outer cheek faces, roof top or visible surround of the glass. The remaining visible candidates cluster around the bottom of the mounting pads and two small spots under the sill. A mark can still be visible when looking up from outside. The check omits bead width, sag, warping and damage during removal.

After cooling, cut the trunks in sections from underneath, supporting the wall close to the tip. Clip the remaining tips individually. Avoid levering against the visor, pulling a whole tree through a slot or shaving the flat spacer seats. Check that both spacers sit flat without rocking. Remove any raised residue before assembly.

The prior two-tab version before adding this slot showed 30–33% less movement under a simulated 10 N load. The display seats were effectively unchanged. This comparison assumes solid material and fixed supports. It cannot predict the assembled car's vibration or hot behavior.

With the display fitted and the loom strain-relieved, check each mount for movement while pressing and releasing the lip and bezel separately. If the entire housing rocks, check the tab contact, spacer stack and fasteners before loading the shell further. With the car stationary, check for a blurred display, buzzing or contact with the column at idle and through a gentle RPM sweep. Repeat after heat soak and check for loose hardware, cracked layers or persistent sag. Resolve any movement or steering interference before driving.

## M5 P-clamp at the driver-side end

This revision replaces the centered slot. Use the exposed section of the fixed cross tube, just outside the central plate. The slot center is 12 mm inboard from the driver-side outer skin and 46.5 mm along the flat return from its lower edge. It measures 5.6 × 15.6 mm through a 9 mm reinforced section. The slot permits 10 mm of adjustment perpendicular to the tube.

The scan fit gives approximately 45 mm tube OD. The reference clamp assumes a 12 mm wide band, 1 mm steel, 0.8 mm compressed lining and 38.2 mm from tube center to ear hole along the mounting face. Nominal reach is 33.2–43.2 mm. Check that your clamp clears the surrounding structure all the way around, the ears seat flat and the holes line up without forcing the plastic. The scan has missing surfaces behind the tube. The clamp and bolt in the viewer are examples only.

Wrap the lined P-clamp around the tube. Rotate both ears together against the flat return. From outside, pass an M5 bolt through both ears and the slot. Fit a wide washer and locking nut inside the holder before installing the screen. The example uses M5 × 20, a 15 mm OD washer and 5 mm tall nut. Verify engagement and clearance with your hardware. The prior two-tab stiffness estimate excludes this attachment.
