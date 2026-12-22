# Rev D lightweight protection review — 2026-11-20

## Additional independent V/I/GND audit — purchase hold

The new voltage/current audit reproduced the ADC-branch math, but corrected the
resistor TCR reference from25°C to **20°C**, per Vishay's fixed-film definition.
At the conservative100 ppm/°C bound, ADC/off-rail maxima are now0.243545/0.213469 V
for−20..+70°C and0.246197/0.215550 V with resistor film temperature to125°C.
Assertions now use the actual0.25 V ADC and0.22 V rail bench thresholds. These
are isolated-branch, settled-DC calculations; they do not prove the installed ground path.

**High-severity installed-harness limitation found:** with a real low-resistance
fuel sender or closed brake switch connected, a+16 V field fault can return
through J2/2 or J4/2 and the shared carrier/FFC ground, bypassing the100 kΩ
resistors. A7 Ω fuel sender could draw about2.3 A from an ideal16 V source before
harness/source limits. Thus not only the sensor, but its return wire and shared
ground path may be endangered. The earlier test rule to disconnect sensors did
not adequately explain this installed-system limitation.

**The final purchase/build is on hold pending return-path resolution.** The saved
hardware notes establish only that the original fuel gauge was disconnected;
they do not establish that both sender wires are isolated from chassis/pump ground.
That missing physical fact determines the suitable simple return protection and
whether the current measurement arrangement can be retained. No speculative
hardware change has been applied to conceal the unresolved point.

The ground audit also confirmed that a broken brake return looks like normal
open-switch state. Preserve an independent warning if present and verify actual
contact operation at the low current before relying on a dashboard indication.
Do not parallel this circuit with a powered warning lamp.

Current inventory has been reconciled to Rev H in PARTS.md, with uncertain old
parts marked as candidates. No new supply or sensor hardware was measured.
The prior scoped bench-review text below is historical context, not a release
of the installed harness.


**Result: the independent review found no circuit or layout blocker for the
specified controlled bench build and positive static 0..+16 V signal envelope.**
This is a paper/artifact review, not completed hardware or automotive qualification.

The design investigation selected grounded high-attenuation dividers, axial bias
blocking diodes and a rail bleed rather than clamps into the host rail. A separate
reviewer challenged the resulting files against TI, Vishay and 4D primary data.

## Checked independently

- Hand-derived intended circuit versus every emitted net and wire row.
- All four R9/R10 populations:43/45/45/47 internal jumpers plus two continuous buses.
- All93 pad identities and their mirrored coordinates; modeled keepout spacing.
- Diode anode/cathode direction, grounded divider paths, required330 Ω bleed,
  NC connections and no brake-to-GPIO14 wire.
- ADS1115 absolute input limits versus recommended conversion range. The off-state
  calculation is survival/non-operation; no valid unpowered readings are claimed.
- Initial-tolerance ADC limit0.241158 V at16 V; pessimistic aggregate off rail
  0.211595 V, including a future third bias diode at its specified leakage bound.
- Nominal fuel estimates at7/33/100/110 Ω: approximately34/157/446/486 counts,
  with the new±0.256 V gain. Actual diode drop, field noise and temperature require
  measured calibration. Brake open/closed must be checked at its low contact current.

## Corrections incorporated

1. Specified Vishay1N4148-TAP rather than an unspecified diode substitution whose
   leakage might invalidate the off-rail bound.
2. Added ≤100 ppm/°C metal-film requirements for all seven divider/bleed resistors.
   The independent thermal calculation gives0.243305 V ADC and0.213281 V rail
   over−20..+70°C. Main-agent arithmetic also checks resistor-body temperature
   to125°C:0.245955 V ADC and0.215360 V rail, still below the stated bench thresholds.
3. Explicitly marked brakeA2 and spare-button firmware as unimplemented provisions.
   Existing firmware uses±4.096 V and reads onlyA0/A1; it skips initialization
   when both calibrations are absent. Brake initialization must not depend on
   having calibrated fuel/oil, and its warning logic needs debounce/hysteresis.
4. Required disconnected/floating rail tests after stored charge decays, detached
   diagnostic controller, and aggregate tests if validating the three-input bound.
5. Corrected the assembly link and documented the exact diode orientation, tolerances
   and new brake routing in the solder guide, not just the design explanation.

## Boundaries that remain

- Positive input faults only, capped at+16 V, carrier ground intact. Negative faults
  can forward-bias the excitation diodes and pull the off rail negative.
- No load-dump, unknown overshoot, ESD-standard, ground-pin battery-short, failed-part,
  or sensor-in-parallel survival claim. Actual sensors/dummies are removed for tests.
- Finite leakage remains; the rail-bleed calculation bounds it instead of asserting
  zero backfeed. Other powered connections can invalidate an isolated-rail test.
- The diode reduces fuel excitation and adds temperature dependence; this is an
  indicative gauge interface, not a precision sensor front end.
- A2 is used for brake, leaving A3 as the one analog spare. GPIO14/27/28 remain free.
- Actual solder joints, supply behavior, input voltages and installed sensor behavior
  must be measured on the standalone board before attaching the display/car.

Sources: [TI ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf),
[Vishay 1N4148](https://www.vishay.com/docs/81857/1n4148.pdf),
[Vishay MRS16 resistors](https://www.vishay.com/docs/28724/mrs16m25.pdf),
[4D P4](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/).

Generated numerical results are in [checks.json](checks.json). Rev C and Rev B are
archived; their pin/gain assumptions must not be mixed into this build.
