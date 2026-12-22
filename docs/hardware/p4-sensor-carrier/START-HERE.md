# Rev E2 — P4 header restored

Use Rev E2 for the carrier's physical layout. P1 is now one **1×7, 2.54 mm header**
for a removable ESP32-P4 harness. The old scattered P1 wire pads are superseded.
The D2 circuit, component values and display-side pin assignments are unchanged.

The already-soldered ADC socket **U1 stays at C26R2–C26R11**. Preserve it.
The board remains 30 × 22 holes; no larger board or ADC harness is prescribed.
See the assembly guide for the exact P1 pin order, connector envelope, jumper
counts and solder connections.

1. [Parts and reuse](PARTS.md).
2. [Assembly and all route instructions](build/assembly.md).
3. [Component placement](build/component-view.svg), [same-orientation wiring](build/wiring-component-orientation.svg), [mirrored underside](build/solder-wiring.svg).
4. [ESP32-P4 harness pin map](CONNECTIONS.md).
5. [Validation and limits](REVIEW.md).

Fit D1/D2/D3 with their bands at K. Fit R8 = 2.20 kΩ, 1%, ≥¼ W as a provisional oil bias. Preserve installed R9/R10. J2/2, J3/2, P1.NC, U1.ALRT and U1.A3 remain electrically isolated.

Dry-fit the P1 header with its actual cable connector and the ADC module.
Preserve insulation at route crossings, and strip only the named endpoint pads.
Inspect and continuity-test before power. The [shared-ground plan](GROUNDING.md)
and bench/vehicle qualification requirements still apply. Modeled geometry is
not physical assembly verification.
