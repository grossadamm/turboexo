# Rev D — lightweight sensor protection

**Hold the final build/purchase decision:** the latest review found that a
connected sender or closed brake switch can carry battery-fault current through
the shared ground, outside the ADC divider protection. Return wiring must be
established and that path resolved. The ADC voltage calculations alone are not
a system-ground protection result.

The current design uses the existing ADC plus **11 resistors, four capacitors and
two ordinary axial diodes**. No new chips, optocouplers or chip adapters.

- [Soldering guide and exact holes](build/assembly.md)
- [Buy/reuse list](PARTS.md)
- [Component face](build/component-view.svg) / [mirrored solder face](build/solder-view.svg)
- [Electrical limits, firmware changes and test sequence](README.md)
- [Independent review](REVIEW.md)

The grounded dividers keep each ADC input below0.25 V including the stated resistor-temperature margins for a+16 V signal fault,
even with the host off. Two diodes block the excitation-resistor backfeed paths;
a330 Ω resistor drains residual rail current. These are calculated design limits,
not completed physical qualification.

**Protection is positive-only, 0..+16 V relative to intact ground.** It does not
cover negative faults, load dump, arbitrary spikes or a battery short on ground.
Actual sensors/switches must be disconnected for fault testing.

Brake now uses ADS1115 A2; GPIO14 is not connected to it. A3 remains the analog
spare, and GPIO14/27/28 remain spare digital pads. This avoids adding a separate
protected digital circuit. Mode and spare button wiring remain as before. Brake A2 and the spare button
are provisions until their firmware handling is added; current ADC firmware also
needs its gain/read loop changed. No firmware was changed here.

Use the new±0.256 V ADC gain and fresh calibration. The divider and bias diode
reduce signal amplitude and add temperature dependence; firmware adaptation and
bench checks are necessary before using readings. Oil remains unplugged.

Rev C is archived in `archive/revC/`; do not use its resistor values or brake wire.
