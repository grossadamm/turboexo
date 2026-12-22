# Rev E2 — grouped P4 header correction

Rev E omitted a physical ESP32-P4 carrier connector. Its scattered P1 solder pads
were electrically connected, but did not meet the assembly requirement. Rev E2
restores a **1×7 header at C29R12–C29R18**, with six harness wires and one NC pin.

The existing U1 ADC socket remains C26R2–C26R11, and all other component hole
positions are retained. The board remains 30 × 22 holes. P1 is a straight male
header plus matching female cable connector; the modeled combined footprint is
17.78 × 3.0 mm. Larger or shrouded housings need their own clearance check.

## Construction changes

The base build uses **10 insulated jumpers, 3 bare rails and 19 adjacent joins**.
The additional insulated routes connect the grouped P1 pins to the existing
circuit. R9 adds W12, R10 adds W5; reserved oil bias adds B07/B08. Use the current
assembly guide for endpoint, bend, tail and crossing instructions.

P1 ground connects to the G1 sensor-ground spine at R15.2. Field return does not
need to pass through the ADC module or its socket joint. The 3.3 V, SDA, SCL,
MODE and SPARE display assignments are unchanged.

## Validation scope

The generator checks modeled component and connector envelopes, board edges,
bare-conductor clearance, declared solder points and electrical equivalence.
A separate emitted-data checker verifies all eight optional populations,
including intermediate copper pads touched by bare rails, NC isolation and the
R15 brake return. It also checks the contiguous P1 header and preserved U1 pads.
The old exact-match assertion against Rev E routes is superseded because P1
routing intentionally changed; the original routes remain archived.

This revision retains the D2 electrical definition, component values and
host assignments. No new powered test or physical fit verification is claimed.
Dry-fit the actual ADC module, P1 header and mating cable connector; inspect and
continuity-test the built board before power. The [shared-ground plan](GROUNDING.md)
and existing bench/vehicle qualification limits still apply.

## Verification commands

```sh
python3 scripts/generate_p4_optimized_carrier.py
python3 scripts/check_p4_optimized_layout.py
python3 scripts/render_p4_optimized_viewer.py
```

[Checks](build/checks.json) · [Assembly](build/assembly.md) · [Harness map](CONNECTIONS.md)

The previous Rev E review and scattered-pad drawings are historical artifacts
under `archive/revE-scattered-P1/`; their construction counts and physical-review
claims do not apply to this revised connector layout.
