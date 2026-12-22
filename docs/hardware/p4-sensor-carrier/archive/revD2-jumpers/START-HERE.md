# Rev D2 — grounded fuel sender correction

**Yes: the current board is approved to solder as a bench prototype**, using the specified parts and
hole map after the normal dry fit. [SG2 shared-ground wiring](GROUNDING.md) is
now part of the design. Use the3V3 OUTPUT solder pad and H4 for the six external wires. No ribbon,
breakout or new carrier component is needed; internal jumpers stay unchanged.

The user confirmed the fuel sender is already vehicle-grounded. Keep that existing
return connection. **Only fuel signal connects to carrier J2/1; J2/2 is unused.**
Do not add a fuel-sender ground wire to the carrier.

For the brake connector, **J4/2 reaches carrier ground through R15, 2.20 kΩ**.
Do not bypass it. This adds one ordinary resistor and limits current in the
carrier's brake-return branch to about7.43 mA at+16 V.

- [Direct pad/H4 connection map — no ribbon](CONNECTIONS.md)
- [Current buy/reuse list](PARTS.md)
- [Updated soldering guide](build/assembly.md)
- [Component face](build/component-view.svg) / [mirrored solder face](build/solder-view.svg)
- [Shared-ground wiring](GROUNDING.md) / [electrical limits](README.md)
- [Independent review](REVIEW.md)

The base circuit now uses **12 resistors, four capacitors and two axial diodes**
with the existing ADS1115. No new chip or adapter. The board still fits30 ×22
holes and has43 base internal jumpers plus two continuous bus wires. Do not mix
the old Rev D returns or Rev D1 FFC pin numbers with this connection map.

The dedicated carrier return bypass is removed; this is not protection for all
vehicle fault-current paths. A sender/switch already tied to chassis can still
carry fault current through that original vehicle wiring. Positive0..+16 V remains
the carrier-branch calculation scope; negative faults and load dump are excluded.

The specified power arrangement is a non-isolated vehicle-to-5 V USB-C supply
with input negative and USB electrical ground common. It joins the sender's vehicle
ground network; the P4 carries that reference through H4 pin3 to the carrier/ADC.
Heavy-load returns stay off the carrier/interface/USB wiring. Keep J2/2 unused.
Keep local button contacts and carrier/ADC mounting isolated from chassis; audit
any additional debug/ECU ground connection before power. Preserve the intended
ground path during installed shutdown.

After soldering: continuity checks, current-limited standalone bench power, then
installed ground-drop/firmware/calibration checks. Shared ground is intentionally
specified; physical voltage drop and vehicle behavior still need commissioning. The
shared USB return can erase the small full-tank signal even when continuity
passes; use the numerical sender-endpoint/load test in GROUNDING.md.

Brake uses A2. With an isolated switch, closed is now around7 mV, not zero;
a chassis-bonded contact may still read near zero. Measure both states before
setting firmware thresholds. Oil remains unplugged and A3 remains spare.
