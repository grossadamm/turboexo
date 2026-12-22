# Rev E2 — parts and reuse inventory

**No ribbon or breakout purchase is required.** Use the3V3 solder pad plus H4.

The fuel-ground clarification is incorporated: keep the existing vehicle return
and leave carrier J2/2 unused. **One extra2.20 kΩ resistor** limits the carrier's
brake return. The electrical parts list is unchanged by the layout optimization; use [SG2 shared-ground power wiring](GROUNDING.md).
Installed ground-offset and electrical tests still precede vehicle use.

**Starting from the documented old Pi board**, the shopping quantities below
assume its 1 kΩ R1 and one 10 kΩ resistor can be recovered undamaged and measured.
They do not assume you bought any Rev B/C parts or that the P4 included a starter kit.

## Buy for Rev E2

| Buy quantity | Item |
|---:|---|
| 2 | 1 kΩ axial resistors, ≥¼ W (three total with old R1) |
| 3 | 100 kΩ, 1%, metal film, ≤100 ppm/°C, ≥¼ W |
| 3 | 1.50 kΩ, 1%, metal film, ≤100 ppm/°C, ≥¼ W |
| 1 | 330 Ω, 1%, metal film, ≤100 ppm/°C, ≥¼ W |
| 1 | **2.20 kΩ, 1%, metal film, ≤100 ppm/°C, ≥¼ W** — Vishay MRS16000C2201FCT00 recommended for R15 |
| 2 | Vishay 1N4148-TAP axial diodes (or verified equivalent leakage specification) |
| 4 | 100 nF nonpolar ceramic capacitors, ≥10 V, preferably X7R; 5.08 mm lead spacing, body ≤6 ×4 mm (e.g. KEMET C322C104K5R5TA) |
| 1 if missing | Isolated-pad perfboard with at least30 ×22 usable holes at2.54 mm; a80 ×60 mm blank is convenient |
| 2 if missing | Normally-open momentary buttons, mode and spare; contacts electrically isolated from mounting metal/chassis |
| If not in existing wire/header stock | One insulated3.3 V pad lead and five insulated female-ended2.54 mm leads for H4; plus one straight 1×7 male header and matching female cable connector for P1 (2.54 mm pitch) |
| If the existing supply does not meet SG2 | Regulated non-isolated vehicle12 V-to-5 V USB-C supply, with input negative/output ground common; no new carrier regulator |

Allow one more 1 kΩ and one 10 kΩ if the old ones cannot be recovered. If you
already bought Rev C parts, use those matching values instead of buying duplicates.
Wire, solder, flux, supports and suitable connectors can come from your existing stock.

## Reuse from the old Pi board

- **ADS1115 module and its removable socket:** retain, subject to normal powered
  function and supply/pull-up checks. The old checkpoint did not confirm ADC operation.
- **Old R1, nominal1 kΩ:** new fuel bias R1.
- **Old R5 or R7, nominal10 kΩ:** new brake bias R7; only one is needed.
- **Five two-pin headers/plugs:** recover from the seven documented old positions
  if undamaged; relabel by function. Old J numbers do not preserve their meanings.
- **Old R9,4.7 kΩ:** one optional I²C pull-up only if measurements show it is needed.
  A second4.7 kΩ is conditional, not an automatic purchase or fitted part.
- Suitable wire and mounting hardware.

The old **1N4148 D1** is a candidate only if its manufacturer/specification and
condition support the reverse-leakage budget. Its generic name alone does not
establish that, so the buy list conservatively includes two new specified diodes.
Do not substitute the old **470 Ω** resistor for the required **330 Ω,1%** bleed.
The **220 µF** wake capacitor does not replace a100 nF filter. The Pi header,
wake optocoupler, UPS and wake circuitry are unused. The old24 ×18-hole layout
is too small for this30 ×22-hole layout; do not reuse its populated board unchanged.

## Total fitted circuit

**No new IC or chip adapter.** The base circuit uses 15 resistors, four capacitors
and three axial diodes. R8 is a provisional 2.20 kΩ oil bias; R9/R10 are installed I²C pull-ups.

| Fitted quantity | Part | Reuse/change |
|---:|---|---|
| 3 | 1 kΩ, ≥¼ W (R1/R5/R6) | Fuel bias, mode and spare; old 1 kΩ parts can be reused |
| 1 | 10 kΩ, ≥¼ W (R7) | Reuse old brake pull-up |
| 3 | **100 kΩ, 1%, ≥¼ W** (R2/R3/R4) | Replaces Rev C's three 1 kΩ sense resistors |
| 3 | **1.50 kΩ, 1%, ≥¼ W** (R11/R12/R13) | Grounded divider resistors, new |
| 1 | **330 Ω, 1%, ≥¼ W** (R14) | Shared rail bleed, new and required |
| 1 | **2.20 kΩ, 1%, ≥¼ W** (R15) | Brake-return current limit; never bypass |
| 1 | **2.20 kΩ, 1%, ≥¼ W** (R8) | Provisional oil excitation; calibrate actual sender |
| 2 | **4.7 kΩ** (R9/R10) | Already installed I²C pull-ups; preserve |
| 3 | **Vishay 1N4148-TAP**, axial DO35 (D1/D2/D3) | Band toward the sensor resistor; reuse an old diode only if its type/leakage is established |
| 4 | 100 nF ceramic ≥10 V, preferably X7R (C1–C4) | Keep Rev C's three, add one for brake; C2/C3 move to ADC-side divider nodes |

All eight divider/bleed/return-limit resistors must be **1% metal film, ≤100 ppm/°C,
rated for at least −40..+125°C**, ≥¼ W. For example, Vishay MRS16
**MRS16000C1003FCT00** (100 kΩ), **MRS16000C1501FCT00** (1.50 kΩ),
and **MRS16000C3300FCT00** (330 Ω) meet the tolerance, size and power needs.
[Manufacturer series specifications](https://www.vishay.com/docs/28724/mrs16m25.pdf).
These tolerances and thermal specifications are part of the protection calculation.
The three 1 kΩ and the 10 kΩ may be 5%, with actual calibration. Resistor bodies
≤6.5 ×3 mm; form leads to10.16 mm. Capacitors use5.08 mm spacing and bodies≤6 ×4 mm.
The 1N4148 diodes use the same10.16 mm span. Use R15 with power derating adequate for0.119 W in the actual enclosure; the
specified MRS16 is0.4 W at70°C. No chip or adapter is added.

For a fresh build, choose isolated-pad perfboard with **30 ×22 usable holes**
at2.54 mm pitch (usable grid73.66 ×53.34 mm; add edge margin). A80 ×60 mm blank
is convenient; count actual holes rather than buying by outer dimensions alone.
Reuse five two-pin headers/plugs for fuel/oil/brake/mode/spare. P1 is a straight
1×7 male header with a matching female cable connector; U1 remains the already-soldered
1×10 female ADC socket. Leave U1 ALRT/A3 and P1 NC electrically unconnected.
Use the P1 body and mating-connector size limits in the assembly guide; larger
shrouded or latching connectors require a fresh clearance check.


If missing: two normally-open momentary buttons with isolated contacts, and the
six ordinary leads in [CONNECTIONS.md](CONNECTIONS.md). **Do not buy gen4-Breakout
or4DFFC-150.** The carrier is powered directly from the existing3V3 OUTPUT pad. Leave all spare-channel circuitry absent. A3 is now the one
free analog channel; GPIO14/27/28 remain available digitally.

This replaces only the Rev D1 host connection. Circuit values and calibration requirements stay unchanged. Rev E2 does change
physical holes and joins: do not use the earlier wiring diagram. J2/2 stays NC
and J4/2 stays through R15. Use the new pad/H4 mapping, not old FFC pin numbers.

## Wiring material for the optimized layout

- Three pieces of tinned solid copper, diameter0.5–0.65 mm, for rails V/G1/G2.
  The guide lists bend paths and lengths; allow extra for forming and trimming.
- Insulated internal jumpers, outside diameter ≤1.25 mm; use the current route
  list in [the assembly guide](build/assembly.md), including the new P1 routes.
- Local joins use untrimmed component tails where specified, or clipped leads.
- Optional pull-up connections are listed separately in the assembly guide.
- Recovered parts with too-short leads are not usable merely because their
  resistance is correct; use another matching part from stock or the spare lead
  join method where the guide permits it.


## Existing ADC socket

The user confirms the female ADC headers are soldered. Preserve them. The Rev E2 coordinate map has U1 at C26R2–C26R11. The ADC socket position is retained while the P1 connector and its routes are revised; it does not certify actual module clearance or solder joints. No ADC harness or replacement male header is prescribed. Dry-fit the ADC module and the P1 header with its mating connector before final assembly.
