# P4 sensor-carrier commissioning — 2026-12-22

Start here for the current physical assembly and pending checks. This note carries
forward the user confirmations in [the migration context](../../../MIGRATION-CONTEXT.md).
Older build instructions and generated coordinates do not override these facts.

## Confirmed and pending

- The user confirmed the full board soldered on November 23; R9/R10 are installed
  and must be preserved. D3/R8 were requested populated in the design; their
  physical installation and oil-temperature calibration are not independently verified.
- The user measured **330 Ω between P1 pin 1 (3V3) and pin 2 (GND)**, consistent
  with R14. This does not establish correct wiring or powered operation.
- **Next pending check, with power disconnected:** continuity from P1 pins
  1/2/3/4 to the ADC module's labelled VDD/GND/SDA/SCL pins respectively.
  No results or successful power-up have been reported.
- The physical board is reported as **18 × 24 holes (01–18 / A–X), 50 × 70 mm**.
  The generated Rev E2 drawing uses **30 × 22 holes**. Do not use its coordinates
  as verified positions on the soldered board or relocate existing components.
- P1 is a removable-harness 1×7 header: **3V3, GND, SDA, SCL, NC, MODE, SPARE**.
  MODE goes to H4/21 GPIO19; SPARE goes to H4/20 GPIO26. It is not a
  straight-through H4 connector. Actual harness continuity remains unverified.
- The selected USB supply is non-isolated; actual carrier-to-vehicle ground
  continuity remains pending. Oil sender curve and firmware conversion remain unverified.

## Washer stalk as MODE

The latest user decision is to use the original right-hand washer pull directly
as MODE. Its original wires end unused in the dash; **no powered wiper setup is
connected to this stalk**. The earlier relay recommendation assumed powered
wipers and is superseded by this clarification.

Proposed connection: **solid blue wire → J11 ground; blue/orange wire → J11
signal**. J11 signal reaches P1 MODE through R5 (1 kΩ). Before connection,
verify the actual wires are open with the stalk released, near zero ohms when
pulled, and do not close in other stalk positions. Insulate unused wires
separately. Wire identity and these continuity results are still unconfirmed.

The source handoff cites the factory washer contact T–R and harness colors:
[1999–2001 workshop manual, 09-18-7](https://www.mellens.net/mazda/Mazda-Miata-1999-2001.pdf#page=691)
and [1999 wiring manual](https://www.mellens.net/mazda/mazda_miata_extra_manual/1999_wiring.pdf#page=33).
These references are carried forward, not newly reverified in this migration.
Internal contacts are shared with other stalk circuitry, so revisit the direct
connection if original powered circuitry is reconnected. Exact MODE firmware
behavior was not verified in this commissioning work; SPARE was documented as
unimplemented in the handoff.

## Preserved artifacts and verification

- [Interactive viewer](build/viewer.html): components, same-orientation wiring,
  and mirrored underside; modeled electrical connectivity, not physical certification.
- [Holder STL](../perfboard-50x70-holder/perfboard-50x70-holder.stl) and
  [holder dimensions/validation](../perfboard-50x70-holder/README.md): preserved;
  no physical test print confirmed.
- Migration checkpoint: `aa1778c6aa3a3e25dc3447f19602bc325077d6bd`.
  On December 21, all **131 SHA256 entries** in
  [the manifest](../../../MIGRATION-MANIFEST.json) matched. Git LFS 3.8.1
  was available, `git lfs pull origin` succeeded, and all **329 LFS files at
  that checkpoint** matched expected sizes and SHA256 values.
- `python3 scripts/check_p4_optimized_layout.py` passed without regeneration:
  electrical equivalence with D3/R8 and R9/R10 installed, intermediate rail
  copper, one lead per hole, adjacent joins, NCs, brake return, and host mapping.
- On December 22 the user authorized documentation, commit, and integration
  into main. Newer main history was retained. The 131 manifested artifacts
  remain unchanged; no design, tune, or firmware changes were made for this task.

The older [ADS1115/Pi Rev H checkpoint](../ads1115/BUILD_STATUS.md) remains
historical evidence. Its pending Pi-header relocation is not a new instruction
for this P4 assembly. Resume with the unpowered ADC continuity results above.
