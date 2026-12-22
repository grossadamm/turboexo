# Simple P4 sensor carrier — Rev C

**Rev C is the current build. Do not buy the Rev B parts list.** The adapter-heavy
version and its scripts are preserved under `archive/revB/` only as history.

Use the existing ADS1115, six 1 kΩ resistors, one 10 kΩ resistor, three 100 nF
capacitors, and the old sensor connectors. All new circuit parts are ordinary
through-hole parts. There is no protection-switch IC, reference IC, optocoupler,
SMD diode, chip adapter, 30-pin H4 carrier header, or H4 ribbon cable to buy.

- [Hole-by-hole assembly and wire list](build/assembly.md)
- [Component face](build/component-view.svg) / [mirrored solder face](build/solder-view.svg)
- [Small buy/reuse list](PARTS.md)
- [Scope and review](REVIEW.md)

## One connection to the P4

Use **one gen4-Breakout and the 30-way Type B user FFC cable** for both supply and
signals. Reuse these if they came with the display. The breakout supports direct
wire soldering; seven wires join its numbered pads to P1 on the little carrier.
It is the user connector, not the LCD connector. The ADC stays separately supported,
connected by its printed pin labels; reuse the old removable socket at that end.

| gen4 breakout / user FFC pad | Carrier P1 | Function |
|---:|---|---|
| 20 | 3V3 | Host's 3.3 V supply |
| 21 | GND | Common ground |
| 6 | SDA | GPIO15 I²C data |
| 7 | SCL | GPIO16 I²C clock |
| 5 | BRAKE | GPIO14 reservoir switch input |
| 10 | MODE | GPIO19 mode button |
| 13 | SPARE | GPIO26 spare button |

Check the actual numbered breakout pads and cable seating before applying power.
No external supply is connected while the host cable is attached. There is no
5 V or 12 V wire on this carrier. H4 remains physically available for a level-adapted ECU serial connection.
This carrier does not implement or establish that interface as installed.

## Circuit

**Fuel:** host 3.3 V → R1 1 kΩ → FUEL node → isolated fuel sender → GND.
C2 100 nF joins FUEL to GND. FUEL → R2 1 kΩ → ADS1115 A0.
The old gauge and any remaining powered OEM/PCM excitation must be isolated.
The extra series resistor is *after* the filter capacitor so capacitor discharge
into an unpowered ADC is current-limited. At nominal 3.3 V, 100 Ω gives about
0.300 V; open gives near 3.3 V; short gives near zero. These are checks, not a
fuel-volume calibration. Use the measured installed sender/tank curve.

**Oil temperature:** OIL → R3 1 kΩ → A1; C3 100 nF joins OIL to GND.
R8 is an empty bias position from 3.3 V to OIL. **Leave J3 unplugged and R8
empty** until the existing Dweekiy sender is characterized. Its single stud is
signal; its body returns through the engine. J3/2 stays NC: do not add an engine
strap through the carrier. Ground-offset verification remains necessary.

**Brake fluid:** 3.3 V → R7 10 kΩ → BRAKE node → R4 1 kΩ → isolated reservoir
switch → GND. BRAKE goes to GPIO14. Closed/low fluid is approximately 0.30 V;
open is high. An unplugged wire also reads high. Verify the actual switch works
at about 0.3 mA and is disconnected from any powered lamp circuit.

**Buttons:** GPIO19 → R5 1 kΩ → mode button → GND. GPIO26 → R6 1 kΩ → spare
button → GND. Use the ESP32's internal pull-ups and software debounce. These are
normally-open dry buttons, with short wiring beside the display. No LED-power
wire belongs on a button signal terminal.

C1 100 nF bypasses the carrier supply near its ADC connection. Keep the ADC lead
short, preferably ≤50 mm, and retain/verify the ADC module's own local bypass.
ADDR goes to GND (0x48); ALRT is unused. The SDA/SCL pull-ups must be to 3.3 V.
R9/R10 are optional 4.7 kΩ positions: leave them empty unless the measured module
pull-ups need supplementing. Never add them blindly.

## Spares without more circuitry

- ADS1115 A2 and A3 stay unused and unread. Their labelled module pads are available
  later, with an input circuit chosen for the actual sensor. **They are not 5 V inputs.**
- GPIO27/28 stay reserved at gen4 pads14/15 (also H4/17–18). No wires or parts now.
- Brightness/replay remain available at gen4 pads11/12 (GPIO20/21), or H4/22–19.
  No extra carrier circuits are built until those buttons are wanted.

## What protection this provides

This is a **passive-sensor, 3.3 V interface** with filtering and series current
limiting. It deliberately drops the assistant-imposed ±24 V miswire target.
It does **not** promise battery-short, load-dump, ESD-standard or powered-off
external-voltage protection. A 12–14 V fault can still damage the ADC or P4;
adding simple rail-clamp diodes would not fix the direct fuel-bias path or prevent
backfeeding. No such diodes are fitted and no misleading protection rating is claimed.

The expected inputs are isolated passive fuel resistance, the characterized oil
sender, and dry switches—not arbitrary vehicle voltage signals. Verify those
conditions before attaching the car wiring. Do not fault-test this simple board
with battery voltage. Vehicle power conditioning stays in the display's existing
regulated supply, outside this sensor carrier.

## Firmware and checks

Keep ADS1115 A0/A1 mapping, I²C1 GPIO15/16, address0x48, single-shot128 SPS and
**±4.096 V** scaling. Rev B's divider/gain changes no longer apply. Existing
raw-count calibration still requires verification; no firmware is changed here.
The existing mode button uses an internal pull-up; add GPIO26 similarly, with
an explicit allowed-pin entry and debounce. Add GPIO14 as an active-low input
without its internal pull-up (R7 provides it) and implement the brake warning.
The default firmware does not run the ADC with empty calibration; raw diagnostic
support is still needed before collecting real calibration.

Before power: check each net, especially the separate GND/3.3 V bars; check all
P1 and ADC labels; confirm no connection from J3/2 to GND. First test using a
current-limited 3.3 V supply with the display/vehicle disconnected, then with
100 Ω fuel substitute and short/open switch substitutes. Confirm 3.3 V at U1,
A0 approximately0.3 V for100 Ω, BRAKE approximately0.30 V closed and3.3 V open.
Do not mistake unknown calibration or disconnected inputs for real readings.

## Primary evidence

- [4D user FFC pinout](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/#30-way-ffc-interface-pinout)
- [gen4-Breakout direct solder pads](https://resources.4dsystems.com.au/datasheets/accessories/gen4-Breakout/)
- [TI ADS1115 supply/input limits](https://www.ti.com/lit/ds/symlink/ads1115.pdf)

The original Pi carrier's Rev H parts and recorded build state were read from
`/Users/adamgross/TunerStudioProjects/TurboExo/docs/hardware/ads1115/`. Its powered
operation was never confirmed in the saved checkpoint; reuse is not proof of a
working ADC or correct existing assembly.
