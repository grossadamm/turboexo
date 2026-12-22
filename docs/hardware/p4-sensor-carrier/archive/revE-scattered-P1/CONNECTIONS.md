# Rev E — direct pad/H4 connections

No ribbon or breakout is used. Display-side pins remain unchanged. **The carrier
pad locations moved in the optimized layout.** P1 is now six independent wire
attachment pads, not a 1×7 connector footprint. Put removable harness connectors
on the free pigtail length away from the board, not over these closely placed pads.

## Wire map

| Carrier P1 | Carrier hole | Display connection |
|---|---|---|
| 3V3 | C27R2 | Solder to the pad labelled **3V3 OUTPUT** |
| GND | C20R6 | **H4 pin 3 — GND** |
| SDA | C27R5 | **H4 pin 25 — GPIO15** |
| SCL | C27R4 | **H4 pin 26 — GPIO16** |
| NC | C28R14 | Leave unconnected |
| MODE | C28R13 | **H4 pin 21 — GPIO19** |
| SPARE | C28R18 | **H4 pin 20 — GPIO26** |

Use insulated female-ended 2.54 mm leads on H4's existing male pins. The 3.3 V
lead is the only connection that needs soldering directly to the display board.
Keep the wires short and provide strain relief so the pad and header contacts
cannot be pulled. Use individually insulated pigtails no more than1.25 mm outside diameter at
the board. A removable inline connector can use stock parts and must sit away
from the component bodies. Do not fit a1×7 housing to the dispersed P1 pads. A special 30-pin cable is not required.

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


## Existing ADC socket

The user confirms the female ADC headers are soldered. Preserve them. The Rev E coordinate map has U1 at C26R2–C26R11. This restoration keeps the earlier pad and route positions; it does not certify actual module clearance or solder joints. No ADC harness or replacement male header is prescribed. Check clearance for the neighboring display pigtails before fitting them.
