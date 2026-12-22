# Rev D2 — direct 3.3 V pad and H4 connections

**No gen4-Breakout, no 4DFFC-150 and no user ribbon connection.** The sensor
circuit, parts values and carrier hole positions are unchanged from D1. Only the
six external wires use different connection points on the display.

## Wire map

| Carrier P1 | Carrier hole | Display connection |
|---|---|---|
| 3V3 | C22R2 | Solder to the pad labelled **3V3 OUTPUT** |
| GND | C23R2 | **H4 pin 3 — GND** |
| SDA | C24R2 | **H4 pin 25 — GPIO15** |
| SCL | C25R2 | **H4 pin 26 — GPIO16** |
| NC | C26R2 | Leave unconnected |
| MODE | C27R2 | **H4 pin 21 — GPIO19** |
| SPARE | C28R2 | **H4 pin 20 — GPIO26** |

Use insulated female-ended 2.54 mm leads on H4's existing male pins. The 3.3 V
lead is the only connection that needs soldering directly to the display board.
Keep the wires short and provide strain relief so the pad and header contacts
cannot be pulled. Use removable carrier-end connections where practical: a
1×7 header/housing or individual insulated sockets on P1 pins can use stock
parts. A special 30-pin cable is not required.

**Do not reuse the old FFC numbering.** H4 pin20 is GPIO26, not 3.3 V.
H4 pins1/2 are 5 V and are not used for this carrier. Brake remains on ADS1115 A2;
do not wire it to H4 pin28/GPIO14. The carrier's P1.NC position remains empty.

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

The current soldering layout is ready to use. Actual pad identification and
continuity checks are normal assembly steps, not a new carrier circuit design.
The shared vehicle-ground plan and post-assembly qualification remain in
[GROUNDING.md](GROUNDING.md).

## Manufacturer evidence

- [H4 pinout](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/#30-way-male-pin-header-pinout)
- [3.3 V output-pad specification](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/#specifications)
- [Official rear layout with the labelled pad pair](https://resources.4dsystems.com.au/datasheets/esp32p4/img/ESP32-P4-Layout.webp)

The official text identifies the solder pads as the shared3.3 V output. This is
not a measurement of the purchased board; verify its actual label and voltage.
