# MacBook continuation — 2026-12-21

**2026-12-22 update:** Migration verification passed: expected HEAD
`aa1778c6aa3a3e25dc3447f19602bc325077d6bd`, all 131 manifest hashes, and all
329 LFS file sizes/hashes at that revision. Git LFS 3.8.1 was already installed;
`git lfs pull origin` succeeded. The independent layout checker passed without
regeneration; viewer HTML and holder STL exist. The user subsequently authorized
documentation, commit, and push to main, superseding the migration-only scope
below. Current commissioning handoff:
[docs/hardware/p4-sensor-carrier/COMMISSIONING.md](docs/hardware/p4-sensor-carrier/COMMISSIONING.md).

User authorized migration via repository checkpoint and a new continuation because T3 thread moves reject Git LFS. This checkpoint preserves the prior checkout and all 131 untracked session artifacts. Original branch/working tree remain untouched. Do not merge this older checkpoint into main without reviewing newer work. Read AGENTS.md and STATUS.md for engine work; this thread's focus is sensor-carrier commissioning.

## Confirmed versus pending

- User confirmed full board soldered November 23. R9/R10 already installed; preserve them. D3/R8 later requested populated in design: R8 provisional 2.20k 1%, >=quarter watt, D3 1N4148-TAP band toward R8. Oil sender curve and firmware calibration remain unverified.
- User measured 330 ohms from carrier P1 pin1 3V3 to pin2 GND, consistent with R14; not proof of all wiring or powered operation.
- Awaiting unpowered continuity checks P1 pins1/2/3/4 to ADC VDD/GND/SDA/SCL at labelled module pins. No results yet; do not claim passed or power-up confirmed.
- Actual user board: 18x24 holes (01–18 and A–X), identified as common 50x70mm. Generated Rev E2 diagram is 30x22. Physical coordinates cannot be assumed to match the assembly. Preserve actual soldering; do not silently relocate anything.
- P1 is a physical 1x7 removable-harness header: 1=3V3 labelled display output pad; 2=GND H4/3; 3=SDA H4/25 GPIO15; 4=SCL H4/26 GPIO16; 5=NC; 6=MODE H4/21 GPIO19; 7=SPARE H4/20 GPIO26. Not a straight-through H4 30-pin connector.
- J11 is MODE button, signal through R5 1k to P1 MODE, other pin GND. J12 same for SPARE via R6. Exact MODE firmware action not verified; SPARE documented unimplemented.
- Fuel J2 pin1 signal, pin2 NC; sender retains vehicle ground. Carrier ground shares vehicle via selected non-isolated USB supply, actual supply continuity pending. Oil J3 pin2 also NC. Brake J4 pin2 via R15 2.2k, not direct ground.

## Latest stalk decision

The user wants unused original right-hand washer pull as MODE. Crucial clarification: NO powered wiper setup connected to this stalk; its original wires end unused in dash. Earlier relay recommendation assumed powered original wipers and is superseded by that clarification. Factory 1999-2001 manual 09-18-7 shows washer closure T-R. Original vehicle harness solid blue=T and blue/orange=R. Proposed direct wiring solid blue to J11 ground, blue/orange to J11 signal. Before connection confirm open released, near0 ohms pulled, other stalk positions no false press, unused wires separately insulated. Actual wire identity/continuity not yet user-confirmed. Internal T is shared with wiper contacts and R with intermittent circuitry; revisit if any original powered circuit is reconnected. Explain with plain wire colors and board labels, not unexplained terminal codes.
Sources: https://www.mellens.net/mazda/Mazda-Miata-1999-2001.pdf#page=691 and https://www.mellens.net/mazda/mazda_miata_extra_manual/1999_wiring.pdf#page=33

## Artifacts

- docs/hardware/p4-sensor-carrier/build/viewer.html: interactive components / same-orientation wiring / mirrored underside. R9/R10, D3/R8 visible by default.
- docs/hardware/p4-sensor-carrier/build/{component-view.svg,wiring-component-orientation.svg,solder-wiring.svg,assembly.md}
- scripts/generate_p4_optimized_carrier.py, check_p4_optimized_layout.py, render_p4_optimized_viewer.py. Electrical equivalence/layout checks last passed with all installed. No physical assembly certification. Historical archives preserve superseded designs. Some prose remains stale; do not treat it as newer than these confirmations.
- docs/hardware/perfboard-50x70-holder/perfboard-50x70-holder.stl plus generate.py/README.md/validation.json. Nominal 50x70x1.6mm PCB; corner spacing46.4x66; clearance9.5mm underneath; overall60x96x12.5mm; four M2x14 screws/nuts and external mounting tabs. Closed single-solid mesh validated, no physical test print confirmed. Generator needs trimesh/manifold3d/numpy/networkx.
- output/learning and output/pdf and tmp/pdfs image preserved too; these include historical diagrams.

## How to resume

User requests migration only. Verify files and LFS availability, report continuation ready, then wait for their next commissioning update. Do not initiate design changes, tune edits, hardware actions, merges or PRs. User strongly dislikes repeated explanations without research, forgotten confirmations, unexplained jargon and unnecessary permission prompts. Discuss preferences before implementing interpretations. Migration manifest records hashes of all transferred untracked files.
