# Rev C simplification review — 2026-11-20

The user rejected the adapter-heavy design and requested a practical hand-soldered
board using few new parts. Rev C restores the basic passive-sensor interface and
uses the gen4 breakout for supply and signals. Rev B is superseded, not combined
with this design. Its old procurement list and scripts are archived.

## Review and checks

One independent investigation checked the minimal circuit and found the single-FFC
connection that removes the H4 header/cable. A second independent review checked
the completed circuit, emitted wire list, small-board placement and mirrored views.

Verified on paper and in generated-data checks:

- Six 1 kΩ resistors, one 10 kΩ resistor and three 100 nF capacitors are fitted.
- 31 base internal insulated jumpers plus two continuous bus wires; each optional
  I²C pull-up adds two wires. All four population cases connect the intended nets.
- No reused holes or intersecting component keepouts; minimum modeled gap1.08 mm.
- All 71 labelled pads retain their identities under the left/right mirror.
- Fuel/oil filter capacitors are BEFORE the ADC series resistors, not directly
  on ADC inputs. The initial nominal3.3 V capacitor-discharge current is limited
  to about3.3 mA by1 kΩ, with finite stored charge; this is not a battery-fault rating.
- FFC20/21 supply,6/7 I²C,5 brake,10 mode and13 spare match 4D's pin table.
- Oil bias and spare channels remain unconnected. J3/2 is NC, not an engine strap.

The review corrected the wording that implied an ECU level adapter was already
installed. It also clarified that the internal two-conductor check excludes the
external pigtail terminations; those must be arranged as described in the assembly
instructions. No physical assembly, ADC communication or vehicle operation was
verified in this task.

## Deliberate reduction in protection scope

The user previously asked for voltage protection. This simpler design **does not
fulfil battery-voltage fault protection**. It supplies filtering and series current
limiting for verified isolated passive senders and dry switches. The previous
±24 V design target was assistant-selected and is dropped, along with its many
ICs, optocouplers and adapters. This tradeoff is stated in the current instructions;
it must not be described as a protected automotive input board.

At14.4 V on fuel, the1 kΩ bias would still feed approximately11.1 mA toward the
host3.3 V rail. Rail-clamp diodes do not remove that path, and they were not added
as cosmetic protection. Do not apply battery-voltage fault tests to Rev C.

## Remaining actual checks

Verify the reused module's supply bypass and I²C pulls, the numbered FFC pads,
isolated fuel wiring, the reservoir's dry-contact behavior at the low wetting
current, and the unpowered board's continuity. Characterize the oil sender and
engine-ground offset before connecting it. The spare button and brake warning
still require their firmware paths; the ADS raw diagnostic/calibration work also
remains. These are not reasons to populate speculative circuitry on spare inputs.

Primary sources: [4D pinout](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/#30-way-ffc-interface-pinout),
[gen4-Breakout](https://resources.4dsystems.com.au/datasheets/accessories/gen4-Breakout/),
[ADS1115 datasheet](https://www.ti.com/lit/ds/symlink/ads1115.pdf).
