# Build the simple Rev C carrier

Rev C is the current design. **Do not buy the Rev B ICs, adapters or large-board
parts.** Those files are archived only as history.

The new build uses the existing ADS1115, **seven resistors and three capacitors**.
It preserves fuel, oil-temperature provision, brake fluid, mode and a spare button.
Spare ADC/GPIO pads remain available, with nothing extra populated now.

1. [Reuse/buy list](PARTS.md): usually five additional1 kΩ resistors and three
   100 nF capacitors, plus whatever small board/buttons/interface cable you lack.
2. [Soldering guide](build/assembly.md): every hole and wire endpoint.
3. [Component face](build/component-view.svg) / [mirrored solder face](build/solder-view.svg).
4. [Connection map and checks](README.md).

The carrier has24 ×18 usable holes on a2.54 mm grid. The base layout has
**31 insulated jumpers and two short continuous bus wires**. P1 uses seven short
wires to the gen4 breakout; U1 connects to the existing separately supported ADC
module by its printed labels. There is no H4 carrier header or large ribbon harness.

This is filtering/current limiting for verified passive sensor and dry-contact
circuits, **not a battery-voltage fault-protected board**. No 5 V/12 V signal
connects to it. Test isolated on the bench first; oil remains unplugged pending
its sender curve and grounding checks.
