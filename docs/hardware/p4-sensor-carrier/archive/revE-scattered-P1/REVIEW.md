# Active build: restored Rev E coordinates

The unapproved expanded layout was removed at the user's request. The existing female ADC socket is retained. The electrical route audit passes for the restored layout; physical module clearance and actual solder joints remain unverified. Historical review below describes the modeled routes, not verification of the assembled socket/module.

# Rev E physical optimization review

**Result: the optimized board is ready for the specified bench solder assembly
after normal part dry-fit.** The independent reviewer found no remaining layout
blocker. This is not a claim of a physically built or vehicle-qualified board.

## Actual construction count

Base population: **4 insulated internal jumpers, 3 continuous bare rail pieces,
and 23 adjacent-pad lead joins**. The joins use component tails where named or
short clipped leads when necessary. The guide assigns20 unique component tails
and three scrap-lead links in the base build; the same reviewed paths are used
if a recovered short tail needs a scrap link instead. This is not four total connections: every
local joint still needs soldering. The six display leads are additional. Preserve the already-soldered female ADC socket; no ADC harness is prescribed.

R9 adds one adjacent join. R10 adds one insulated wire. Both fitted therefore
use5 insulated jumpers,3 rails and24 local joins. Oil D3/R8 remain absent; their
reserved connections were checked as a future population but are not released
for use before sender characterization.

## Electrical equivalence

The approved D2 definition is frozen in `electrical-definition.json`. The new
layout preserves every component value, pin-to-net assignment, population flag,
NC and external display mapping. Only the physical coordinates and construction
method change. In particular:

- J2/2, J3/2, P1.NC, U1.ALRT and U1.A3 stay isolated.
- J4/2 connects only to R15/1; R15/2 reaches GND. There is no bare-rail bypass.
- The ADC inputs, divider bottoms, bias diode polarities and required R14 remain.
- The sensor ground spine meets host ground separately from the ADC module's
  ground connection; field return current does not use the ADC module ground lead.

The implementation checker and a separate emitted-data checker both pass all
eight combinations of optional pull-ups and the reserved oil pair. The independent
checker includes **every copper pad touched by a bare rail**, not just labelled
solder endpoints. The original protection calculations are retained unchanged.

## Physical review

An independent agent reviewed the actual placement, bare route geometry, wire
crossings, component/lead envelopes, assembly instructions and rendered views.
The review verified every part table entry, every mirrored route vertex and
solder point against the data. Improvements made during review:

- Moved R15 to row22 and the P1 ground pad to C20R6 to increase lead/body clearance.
- Added defined support anchors on long rail spans and bends.
- Corrected overlapping B08/B09 labels.
- Explicitly instructed loading/holding parts and pigtails before soldering, and
  retaining the tails needed for short joins.
- Specified three-way lap joints at ADC join pads and optional SDA/SCL junctions;
  no multiple leads are forced through one hole.
- Made P1 individual pigtail pads, with all disconnect housings off-board. A1×7
  connector housing no longer fits this footprint.

Checked maximum copper-pad diameter2.2 mm, bare-conductor diameter0.65 mm,
and insulated-wire diameter1.25 mm. The tightest modeled bare-to-adjacent copper
clearance is0.371 mm at0.65 mm conductor (about0.441 mm at0.51 mm). Full-population
body clearance is0.415 mm and top-lead clearance0.565 mm. Actual fit remains a
dry-fit check, particularly optional pull-ups and pigtail insulation.

The five intentional insulated crossings are documented. Bare wires may meet
only at declared same-net joints. W4 goes over W3; insulation stays intact where
jumpers cross G1. Strip only the endpoint area and center bare wire on its pad.
Use a90×70 mm blank if available; the minimum centered80×60 mm envelope also
passed with1.67 mm modeled body-edge margin.

## Verification commands

```
python3 scripts/generate_p4_optimized_carrier.py
python3 scripts/check_p4_optimized_layout.py
python3 scripts/render_p4_optimized_viewer.py
```

[Checks](build/checks.json) · [Assembly](build/assembly.md) · [Display connections](CONNECTIONS.md)

The [shared-ground installation](GROUNDING.md), input-fault limits, firmware
adaptation, physical bench tests and calibration remain applicable. This physical
optimization neither fixes nor conceals the existing installation-specific ground
offset question. It makes the same reviewed circuit substantially easier to solder.
The old43-jumper drawings are archived under `archive/revD2-jumpers/`.


