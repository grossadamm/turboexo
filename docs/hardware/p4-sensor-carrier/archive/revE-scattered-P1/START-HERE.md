# Rev E — the optimized soldering layout

**Build this layout, not the earlier jumper-heavy drawings.** The electrical
circuit and component values stay unchanged.

The base board uses:

- **4 insulated jumpers** — W1–W4.
- **3 continuous bare rails** — V, G1 and G2.
- **23 short adjacent-pad joins** — 20 can use component tails; three use clipped
  scrap leads. Use scrap as the fallback when a recovered tail is too short.

The six display leads are separate; there is no ADC harness.
The board remains30 ×22 holes on2.54 mm isolated-pad perfboard. No new IC, adapter
or board type is required. Most local connections now solder directly beside the
components they connect.

1. [Parts and reusable components](PARTS.md).
2. [Assembly guide: placement, rail bends, every join and the four jumpers](build/assembly.md).
3. [Component side](build/component-view.svg) / [mirrored soldering diagram](build/solder-wiring.svg).
4. [Display connection map](CONNECTIONS.md) — same3V3 solder pad/H4 pins, **restored Rev E carrier pad positions**.

P1 is now separate wire pads, not a1×7 header. Keep disconnect housings on the
free cable length. U1 is a 1×10 female socket receiving the ADC module directly; preserve the already-soldered socket. Actual module clearance remains unverified.
Fit D1/D2 with their bands at K, and use the specified resistor ratings. Leave
R8/D3 empty and R9/R10 absent unless needed. J2/2, J3/2, P1.NC, U1.ALRT and U1.A3
remain isolated.

The independent layout review checked all eight optional-part combinations,
including the copper pads crossed by the bare rails, NC isolation, body/lead
clearances, solder points, mirrored coordinates and the R15 brake return.
[Review](REVIEW.md) · [Geometry/connectivity results](build/checks.json).

Dry-fit the actual parts, then assemble in the guide's order: parts held in place,
rails, local joins, insulated jumpers. Keep insulation at marked crossings and
solder only the specified junctions. Inspect and continuity-test before power.
The existing [shared-ground](GROUNDING.md), bench and vehicle commissioning limits
still apply; no physical board has been tested by the assistant.


## Existing ADC socket

The user confirms the female ADC headers are soldered. Preserve them. The Rev E coordinate map has U1 at C26R2–C26R11. This restoration keeps the earlier pad and route positions; it does not certify actual module clearance or solder joints. No ADC harness or replacement male header is prescribed. Check clearance for the neighboring display pigtails before fitting them.
