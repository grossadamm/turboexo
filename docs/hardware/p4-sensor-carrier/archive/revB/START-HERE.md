# Soldering the P4 sensor carrier

This is the physical build: **one 160 × 100 mm Roth RE200-LF perfboard**,
with exact component holes, both viewing directions and a numbered wire list.
It connects by a short cable to the P4, so display stacking clearance is not
part of the board layout.

1. Get the [specified parts](PARTS.md). Small semiconductors first solder onto
   the specified adapters; everything then mounts on the perfboard. This is a
   mixed through-hole/adapter build, not an all-through-hole chip selection.
2. Follow [the assembly guide](build/assembly.md), starting with the board marks
   and adapter orientation. Its placement table gives every component hole and
   the numbered list gives every wire's endpoints.
3. Use [the interactive soldering viewer](build/viewer.html) while working:
   switch component/solder sides, zoom, select a component, or step through the
   wire list. The red and green circles mark the two holes for the selected wire.
4. Keep the P4 and car disconnected for continuity checks and first powered
   bench tests. [The electrical test sequence](README.md#bench-qualification-before-vehicle-use)
   separates basic power checks from subsequent protection testing.

Printable/openable drawings:

- [Component side](build/component-view.svg)
- [Mirrored solder side](build/solder-view.svg)

## Construction details that matter

- Board coordinates are fixed to the holes. C01R01 is upper left from the
  component side and upper right from the solder side. Do not renumber after flipping.
- Carrier J1 is **male, facing up**, with solder joints below. Both cable ends
  are female. There is no socket underneath covering the wire terminations.
- UB0's flat face points toward the top edge/R01. The guide specifies the exact
  numbered pins; do not use a remembered transistor pinout.
- PA0005 and IPC0142 use the supplied **underside SMT pin strips**, assembled
  with the manufacturer jig. Artekit uses through-hole pin strips. Their methods differ.
- There are **150 insulated jumpers and two continuous bus wires** in the base
  build. Fitting both extra I²C pull-ups adds four jumpers. Prepare both wire ends
  before soldering any pad that needs two wires; test nets as you complete them.
- Leave the 21 optional bias parts absent. The two spare analog inputs are
  voltage inputs as built. Oil's connector is present but remains unplugged.
- Use short insulated wiring and at least 10 mm clearance below the board.
  This is point-to-point wiring on isolated pads, not stripboard with hidden connections.

## What was checked

The layout was independently reviewed against the manufacturer adapter/package
maps. The review caught and corrected the reference's flat-face orientation and
the Proto Advantage pin-assembly method. Separate programmatic checks confirm:

- Every populated electrical pin is assigned exactly one hole.
- No modeled component bodies or axial leads collide; minimum body gap is 1.08 mm.
- All 52 nets connect correctly in all four optional pull-up configurations.
- NC pins remain isolated and no pad takes more than two jumper/bus conductors in addition to its component lead.
- The two views mirror the geometry while preserving the hole coordinates.

[Detailed build checks](build/checks.json) · [Electrical review](REVIEW.md)

This is a solderable **bench-prototype build**, not a claim of tested automotive
hardware. Actual joints, adapter fit and cable engagement still get checked during
construction. Fault-transition tests, installed ground behavior, firmware adaptation
and oil-sender calibration remain necessary before vehicle use.
