# ESP32-P4 sensor carrier — Rev A1 circuit

**HOLD — bench-only electrical draft, not released for vehicle hookup or
soldering.** Independent review found unresolved input-fault protection and
physical assembly requirements. See [review findings and release gates](REVIEW.md).
Rev A1 fixes the oil connector ground ambiguity and adds UART/button access;
it does not claim the remaining blockers are solved.

Designed 2026-11-19 for the **4D Systems ESP32-P4-70**, its H4 header,
the existing blue ADS1115 breakout, Miata fuel sender, Dweekiy oil-temperature
sender, and Miata brake-fluid reservoir switch. Electrical design for a
hand-soldered prototype; not a verified physical layout or vehicle-qualified PCB.

![Circuit schematic](schematic.svg)

## Design decision: use the host's 3.3 V

Use a **2×15, 2.54 mm female socket** mating with the P4's male H4 header.
H4 carries the I²C signals, brake signal, and ground. A separate two-wire J5
power lead takes **the P4's own 3.3 V and ground** from the user FFC breakout,
pins 20 and 21 respectively. The user FFC is the 30-contact interface, NOT
the 40-contact display cable. Manufacturer documentation also identifies
3.3 V output pads, but no unverified pad location is prescribed here.

This replaces the initially proposed separate 5-to-3.3 V regulator. Two
regulators sharing a 5 V input do not necessarily start and stop together;
the separate rail could feed unpowered P4 pins through pull-ups. Sharing the
host rail removes that independent supply. **No regulator, UPS, wake circuit,
or optocoupler is required on this carrier.** Do not power J5 independently.

H4 pins 1/2 carry 5 V and are **unconnected on this carrier**. This board does
not supply the display. Power the display using its existing regulated input.
The source specification allows 100–200 mA user draw from FFC/20; this design
allocates under 15 mA including a future 1 kΩ oil bias and I²C pull-ups, before
unknown breakout LEDs or other accessories. Measure actual consumption.

## Connector and net assignments

These are electrical pin numbers, not a drawing viewed from the solder side.
Carrier J1 contact N must mate with P4 H4 contact N. Do not count by eye from
an unspecified viewing direction. See netlist.json for every connected contact.

| Carrier | P4 connection | Net / purpose |
|---|---|---|
| J1/3, J1/4 | H4/3, H4/4 | GND |
| J1/25 | H4/25, GPIO15 | SDA |
| J1/26 | H4/26, GPIO16 | SCL |
| J1/28 | H4/28, GPIO14 | BRAKE_IN, active low |
| J5/1 | User FFC/20 via breakout | HOST_3V3 |
| J5/2 | User FFC/21 via breakout | GND |
| J2/1, J2/2 | Fuel sender signal, dedicated return | FUEL, GND |
| J3/1, J3/2 | Oil sender stud, unused contact | OIL, NC |
| J4/1, J4/2 | Isolated reservoir switch contacts | BRAKE_SW, GND |
| J6/1, J6/2 | H4/23 GPIO17, H4/24 GPIO18 | P4_TX, P4_RX; 3.3 V logic only |
| J6/3, J6/4 | H4/21 GPIO19, H4/22 GPIO20 | MODE, BRIGHTNESS |
| J6/5, J6/6 | H4/19 GPIO21, H4/3–4 | REPLAY, GND |

J1 additionally carries the five J6 GPIO nets listed above. All remaining J1
contacts are unconnected, including 5 V and ESP-EN. J6 is a 2×3 access header
preserving GPIO17/18 ECU UART and GPIO19/20/21 dash-button access while J1 covers
H4. These are direct connections, with no UART level adaptation: connect only
the 3.3 V side of an appropriate ECU adapter. Do not attach 5 V UA4C TX directly.
J6 is not an approved ECU interface by itself: keep the ECU disconnected until
level translation and ECU-on/display-off backfeed behavior are verified.
Buttons connect their input to J6/6; they use the firmware's existing pull-ups.
J6 numbering is electrical; mating/solder-side orientation remains a layout task.

J1 candidate: **Samtec SSW-115-02-S-D**, 2×15 through-hole female socket.
Pitch/contact count match; post engagement length, body clearance and stack
height on the purchased display remain to be checked before ordering/layout.
The socket faces the P4; solder tails and wire terminations must remain accessible
on the opposite face. Do not repeat the old underside-socket/underside-wiring
conflict. Use mechanically supported perfboard and strain relief, not the header
alone as a vibration mount.

For J5 use the passive **4D gen4-Breakout**, a 30-contact **0.5 mm pitch FFC breakout** exposing each pin separately.
The 4D supplied cable has opposite-side contacts (Type B). The breakout's contact
side and numbering can reverse the apparent order: verify continuity from the
actual module pin 20 to J5/1 and pin 21 to J5/2. No specific generic breakout
pin numbering is assumed. Only those two breakout pads connect to this carrier.

## Circuit connections

**U1 is the existing ADS1115 breakout**, not the bare IC pin numbering:
VDD → HOST_3V3; GND and ADDR → GND; SDA → SDA; SCL → SCL;
A0 → FUEL_ADC; A1 → OIL_ADC; A2/A3 → GND; ALRT left unconnected.
The address is 0x48 with ADDR grounded. Disable the comparator in firmware.
Place C1=100 nF and C2=1 µF from HOST_3V3 to GND near the breakout supply pins.

**Fuel:** R1=1 kΩ from HOST_3V3 to FUEL. J2/1 connects FUEL to the original
sender, whose other terminal returns through J2/2. R2=1 kΩ from FUEL to
FUEL_ADC; C3=100 nF from FUEL_ADC to GND; FUEL_ADC goes to A0.
The old gauge/excitation must be disconnected. Also verify isolation from any
remaining OEM PCM path and pump/chassis return; removing only the gauge does not
establish isolation. Check the disconnected sender wiring unpowered for continuity
and separately for externally applied voltage in relevant key states, with this
carrier unplugged. This preserves the previous
1 kΩ bias and adds a small ADC input RC filter.

**Oil temperature:** identical arrangement using R3 (socketed, initially empty)
from HOST_3V3 to OIL, R4=1 kΩ from OIL to OIL_ADC, C4=100 nF from OIL_ADC to
GND, and A1. Leave J3 disconnected and oil acquisition disabled until R3 and
the calibration are established. The Dweekiy B07ZYWMV89 has one stud and returns
through its metal body/engine. **J3/2 is NC: do not add a wire from the engine
or sender body to carrier ground.** Such a wire would be a parallel engine-to-host
ground path, regardless of calling it a signal return. The sender would reference
the existing vehicle ground system, whose offset must be measured during cranking
and running before this single-ended interface can be accepted. A protected
reference-aware interface or isolated two-terminal sender may be required.
A 1 kΩ R3 is a possible characterization value, not a selected operating value.
At 3.3 V its worst-case sender dissipation would be 2.72 mW; whether that is
acceptable for this sender is unverified. Measure resistance at known temperatures
first, then choose bias and repeat measurements under excitation to assess heating.

**Brake fluid:** R5=10 kΩ from HOST_3V3 to BRAKE_IN; C5=100 nF from BRAKE_IN
to GND; R6=1 kΩ from BRAKE_IN to BRAKE_SW (J4/1). J4/2 → GND. BRAKE_IN
goes to GPIO14. The independent dry switch closes below MIN: nominal LOW is
3.3×1k/(10k+1k)=0.300 V; open is 3.3 V. Do not connect this to a powered
warning-lamp line. An unplugged/broken switch wire also reads HIGH; this circuit
does not provide wire-break detection. This is a reservoir warning, not a pedal
or parking-brake input.

**I²C:** reserve R7/R8=4.7 kΩ from SDA/SCL to HOST_3V3. Fit only after checking
the actual breakout's existing pull-ups; target one effective pair, approximately
2.2–4.7 kΩ for a short 100 kHz bus. Do not blindly add them in parallel.
Verify that the actual ADS1115 chip's supply equals HOST_3V3: a different module
with a regulator behind a VIN pin is not automatically interchangeable with this
VDD-labeled breakout. Analog excitation must not exceed the ADC's actual supply.
All pulls must go to HOST_3V3, not 5 V. Keep the bus on/near the carrier;
do not run I²C along the vehicle harness. GPIO internal pulls are not the intended
bus pull-ups. At 4.7 kΩ each LOW draws about 0.70 mA. Verify actual bus rise time
and low voltage; a nominal resistor value alone does not establish signal quality.

These series resistors/capacitors are noise filters, **not 12 V fault protection**.
No rail-clamp diode is included that might dump a fault into the shared P4 supply.
The design assumes isolated passive sensors and a protected display supply.
Harness transient/ESD and accidental battery-contact tolerance have not been
qualified; it must not be represented as an automotive-protected input module.
A battery fault on FUEL can inject current directly into HOST_3V3 through R1,
not just through the ADC filter resistor. At 14.4 V, (14.4−3.3)/1k=11.1 mA
flows toward that rail; a regulator's output-current rating is not a sink rating.
The ADC clamp path through R2 can also exceed its 10 mA absolute input-current
limit. Oil and brake inputs likewise lack a qualified fault barrier. **Vehicle
connection is blocked until protection is designed and verified.** Use only
isolated resistor/switch substitutes for present bench tests. Do not perform a
battery-fault injection test on the P4 or this unprotected draft.

## Parts list

All resistors 1% metal film, 0.25 W or greater; capacitors nonpolar ceramic,
X7R preferred, at least 10 V. Through-hole parts suit perfboard.

| Ref | Qty | Part / value | Fit |
|---|---:|---|---|
| J1 | 1 | 2×15 female socket, 2.54 mm; Samtec SSW-115-02-S-D candidate | After mechanical fit check |
| U1 | 1 | Existing blue 10-pin ADS1115 breakout | Socketed; verify its pin labels |
| U1 socket | 1 | 1×10 female socket matching measured breakout pitch | Yes |
| J2–J5 | 4 | Polarized 2-position cable connectors; matching plugs | Yes; mark pin 1 |
| J6 | 1 | 2×3, 2.54 mm access header with matching keyed connector | Layout/orientation pending |
| R1, R2, R4, R6 | 4 | 1 kΩ | Yes |
| R3 | 1 position | Two-pin resistor socket; value TBD | Empty |
| R5 | 1 | 10 kΩ | Yes |
| R7, R8 | 2 | 4.7 kΩ I²C pull-ups | Conditional on breakout inspection |
| C1, C3, C4, C5 | 4 | 100 nF | Yes |
| C2 | 1 | 1 µF | Yes |
| FFC adapter | 1 | 4D gen4-Breakout and 30-way, 0.5 mm Type B cable | Host 3.3 V access |
| Board/support | 1 set | Double-sided isolated-pad perfboard, insulated wire, spacers, strain relief | Size after fit check |

Reuse the ADC and suitable resistors/connectors from the old board if desired.
Do not reuse a 40-pin Pi socket as though it has the P4 pin assignment.
No exact perfboard hole placement or final mounting envelope is implied here.

## Firmware contract and calibration

The existing firmware branch uses external I²C1 on GPIO15/16, address 0x48,
A0 fuel / A1 oil, single-shot **±4.096 V, 128 samples/s** conversions.
Keep those settings for this revision. ±4.096 V is ADC scaling, not permission
to exceed the 3.3 V supply on an input. Poll conversion-ready or preserve the
existing completion check before using a result after changing channels.
The RC settling time is well below one 7.8125 ms conversion at these values.

Add GPIO14 as input with internal pulls disabled (R5 supplies the pull-up), and
require 50 ms of stable state before changing the displayed brake-fluid warning.
Until initialized, show unknown; HIGH means open circuit/normal switch state,
not proof of good fluid or intact wiring. No firmware was changed by this design.

Nominal fuel calculation: V(A0)=3.3 R_sender/(1000+R_sender), ignoring small ADC
loading. At this gain 1 count=125 µV. Approximate checks:

| Substitute resistance | Voltage | ADC count | Meaning |
|---:|---:|---:|---|
| 0 Ω | 0 V | 0 | Short/check only |
| 7 Ω | 0.02294 V | 184 | Nominal factory full float inspection point |
| 32.5 Ω | 0.10387 V | 831 | Nominal factory halfway float inspection point |
| 95 Ω | 0.28630 V | 2290 | Nominal factory empty float inspection point |
| 110 Ω | 0.32703 V | 2616 | User's reported very-empty observation |
| Open | ≈3.3 V | ≈26400 | Wiring/open-circuit check, not an empty tank |

These are circuit calculations, not a tank-volume calibration. Use measured
counts against known fuel quantities for the firmware knots. Oil requires its
own measured resistance/temperature curve; no lookalike curve is substituted.
Shared 3.3 V is not a precision reference: ADS1115 uses an internal reference,
so excitation changes affect raw counts. Measure supply during calibration;
if its variation is material, a later A2 excitation measurement can compensate.
A2 is grounded in this revision, not silently enabled for that purpose.

## Assembly acceptance

1. Identify module revision and H4 pin 1; check socket engagement and clearance.
   Keep all work unpowered; support the carrier independently. Establish FFC
   contact orientation and continuity before plugging it into the P4.
2. With U1 removed and sensors unplugged, check every net against netlist.json.
   Verify no HOST_3V3-to-GND short and no carrier connection to H4/1 or H4/2.
   Confirm the J5 feed really reaches host FFC/20, not a mirrored pin.
3. Power only the P4. Measure J5/1 and U1 VDD against GND: nominal 3.3 V.
   Power off before fitting U1. Check its existing pull-up connections/values,
   then populate R7/R8 only as needed.
4. Use dedicated diagnostic firmware that enables the bus and reports raw counts
   without calibration. The current dashboard intentionally skips I²C when its
   calibration profiles are empty; the default image cannot perform this test.
   Do not enter fake calibration knots just to make the bus start. The diagnostic
   firmware/tool remains to be supplied. Then verify ACK at 0x48 and raw A0 using measured 7, 33, 100/110 Ω resistors and
   open circuit. Compare using measured supply/resistor values, initially within
   5% at nonzero resistor points; for a direct short use an absolute residual of
   no more than 1 mV (8 counts) as an initial bench check. Investigate failures
   rather than entering a compensating fake calibration. Open and short readings
   are fault checks, not valid fuel-percentage calibration endpoints.
5. J4 open: BRAKE_IN ≈3.3 V; J4 short: ≈0.30 V. Check firmware polarity and debounce.
6. Observe HOST_3V3, SDA/SCL, BRAKE_IN and ADC inputs during power-up/down and
   brownout, including open substitute senders. Input capacitors can retain charge
   briefly during fast supply collapse; verify input-to-supply limits dynamically.
   Ensure no outside source holds signals powered. The shared rail is intentional,
   not a hot-plug design.
7. Complete oil characterization and fuel quantity calibration before enabling
   engineering readings. Check engine-ground offset and harness noise while
   cranking/running with an appropriate meter, not by connecting this unprotected
   draft to the car. Complete the protection design before vehicle acceptance.

## Evidence and provenance

- [4D series documentation](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/):
  user FFC and H4 pinout; 3.3 V output; FFC pitch/contact orientation.
- [4D datasheet R1.1](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/ESP32-P4_Series_Datasheet_R_1_1.pdf):
  H4 p.10; rev1.4 schematic p.55. GPIO14 shown on user connectors, with no onboard
  peripheral connection. Physical PCB revision and accessories still require checking.
- [Samtec SSW-115-02-S-D](https://www.samtec.com/products/ssw-115-02-s-d): mating socket candidate.
- [4D gen4-Breakout](https://resources.4dsystems.com.au/datasheets/accessories/gen4-Breakout/):
  passive numbered pads for all 30 FFC connections; no programmer electronics.
- [TI ADS1115 datasheet Rev E](https://www.ti.com/lit/ds/symlink/ads1115.pdf):
  supply/analog limits, pull-ups, address selection, single-cycle settling, PGA scale.
- Prior hardware record read from `/Users/adamgross/TunerStudioProjects/TurboExo/`
  `docs/REFERENCE.md` and `docs/hardware/ads1115/{BUILD_STATUS.md,revH/layout_spec.json}`.
  That later sensor work is absent from this older task checkout; it was read,
  not merged or modified. Last checkpoint did not confirm powered ADC communication.
- Existing P4 code inspected read-only in worktree
  `/Users/adamgross/dev/t3-worktrees/TurboExo/t3-22b12dda-b93f1301a89e0543/firmware/cluster/`.
  Pin contract checked in `main/platform.hpp`, ADC behavior in `main/ads1115.cpp`.

The new circuit does not change ECU sensor assignments, tune files, the earlier
carrier artifacts, or the active P4 firmware branch.
