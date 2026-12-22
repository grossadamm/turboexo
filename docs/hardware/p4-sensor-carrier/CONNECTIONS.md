# Rev E2 — P1 header and ESP32-P4 harness

P1 is a grouped 1×7, 2.54 mm carrier header for a removable display harness.
The display-side 3V3 pad and H4 signal assignments are unchanged. Use the
Rev E2 pin table below; the former scattered P1 pads are superseded.

## Wire map

| P1 pin | Signal | Carrier hole | Display connection |
|---:|---|---|---|
| 1 | 3V3 | C29R12 | Solder to the pad labelled **3V3 OUTPUT** |
| 2 | GND | C29R13 | **H4 pin 3 — GND** |
| 3 | SDA | C29R14 | **H4 pin 25 — GPIO15** |
| 4 | SCL | C29R15 | **H4 pin 26 — GPIO16** |
| 5 | NC | C29R16 | Leave electrically unconnected; no harness wire |
| 6 | MODE | C29R17 | **H4 pin 21 — GPIO19** |
| 7 | SPARE | C29R18 | **H4 pin 20 — GPIO26** |

Pin 1 is the top end in the component-face diagram. P1 is the carrier connector,
not a pin-for-pin mate to the display's H4 header. The harness maps between them.
The modeled header plus mating housing footprint is **17.78 mm along the row ×
3.0 mm across it**; larger housings need a clearance check. Dry-fit the actual parts.

Use insulated female-ended 2.54 mm leads on H4's existing male pins. The 3.3 V
lead is the only connection that needs soldering directly to the display board.
Keep the wires short and provide strain relief so the pad and header contacts
cannot be pulled. Fit a matching 1×7 female cable connector to the carrier's
male P1 header, with six contacts wired and the NC position unused. Mark pin 1
on both halves and verify orientation before plugging in; an unshrouded header
is not mechanically polarized. A special 30-pin cable is not required.

**Do not reuse the old FFC numbering.** H4 pin20 is GPIO26, not 3.3 V.
H4 pins1/2 are 5 V and are not used for this carrier. Brake remains on ADS1115 A2;
do not wire it to H4 pin28/GPIO14. P1 pin 5 remains electrically isolated and has no harness wire.

## Identify the actual pad and header

In the manufacturer's rear layout with the USB ports at the top, the upper-right
pair of solder pads is labelled **3V3 OUTPUT / GND**. The upper pad is 3.3 V;
the lower is GND. Use the actual silkscreen, not position alone. Do not mistake
a GPIO labelled IO3 for a 3.3 V output.

For H4 in that same rear view, pin1 is bottom right and pin2 bottom left; odd
pins ascend the right column. The printed GPIO labels provide a cross-check
for SDA/IO15, SCL/IO16, MODE/IO19 and SPARE/IO26.

1. With the carrier disconnected, identify the labelled output pad. Power the
   display normally and measure approximately3.3 V from that pad to H4 GND.
2. Remove USB and every other power source before soldering the output lead.
   Solder the insulated pigtail and support it mechanically; avoid bridging the
   neighbouring ground pad. Do not solder while powered.
3. Check the six wires by continuity and labels before mating P1. In particular,
   confirm that P1.3V3 does not reach either H4 5 V pin.
4. For standalone carrier bench power/fault tests, disconnect **all six display
   connections**, including the solder-pad lead at its removable carrier end.
   Unplugging USB alone does not disconnect the P4 from that lead. Never feed
   bench3.3 V into the still-connected display output or through its GPIO lines.

The modeled routing must still be checked against the actual header, mating
connector and assembled board. Confirm pin identity and continuity before power.
The shared vehicle-ground plan and post-assembly qualification remain in
[GROUNDING.md](GROUNDING.md).

## Manufacturer evidence

- [H4 pinout](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/#30-way-male-pin-header-pinout)
- [3.3 V output-pad specification](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/#specifications)
- [Official rear layout with the labelled pad pair](https://resources.4dsystems.com.au/datasheets/esp32p4/img/ESP32-P4-Layout.webp)

The official text identifies the solder pads as the shared3.3 V output. This is
not a measurement of the purchased board; verify its actual label and voltage.


## Existing ADC socket

The user confirms the female ADC headers are soldered. Preserve them. The Rev E2 coordinate map has U1 at C26R2–C26R11. The ADC socket position is retained while the P1 connector and its routes are revised; it does not certify actual module clearance or solder joints. No ADC harness or replacement male header is prescribed. Dry-fit the ADC module and the P1 header with its mating connector before final assembly.
