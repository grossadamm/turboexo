# Rev D — lightweight positive-voltage protection

**Rev D replaces Rev C.** It keeps the existing ADS1115 and uses ordinary axial
resistors, two axial 1N4148 diodes, and four ceramic capacitors. No new ICs,
optocouplers, SMD parts, chip adapters or separate power regulator.

[Build guide](build/assembly.md) · [Parts](PARTS.md) · [Review](REVIEW.md)

## Exactly what it targets

Calculated protection envelope: **0 to +16 V on the fuel, oil or brake SIGNAL
terminal, relative to an intact carrier ground**, whether the P4 is on or off.
This covers a bounded positive 12 V-wire contact; it is not an automotive transient
certification. The ADC branches are protected in this model; this does **not** establish
system protection with a sensor connected. A closed brake switch or low-resistance
fuel sender can route fault current through its direct J4/2 or J2/2 return and the
shared breakout ground, bypassing the 100 kΩ resistors. That return path remains
an unresolved build/purchase issue. Disconnect actual sensors/switches for fault tests.

**Not covered:** negative-voltage faults, spikes above +16 V, load dump, standardized
ESD, battery voltage on a ground pin, wrong FFC wiring, or a failed/open protection
resistor/diode. A negative field voltage can forward-bias the excitation diode and
pull an unpowered host rail negative. Do not infer a bidirectional rating.

The limits below are design calculations, not completed hardware fault testing.
No data are valid with the host off; the objective then is avoiding damage and
significant phantom powering, not maintaining ADC operation.

## Three small identical sensing networks

Use 1% metal-film divider/bleed resistors with ≤100 ppm/°C temperature coefficient,
rated −40..+125°C or wider, ≥¼ W. Each field signal goes through **100 kΩ, 1%** to its ADC pin. Each ADC pin has
**1.50 kΩ, 1%** and **100 nF** to ground. The dividers—not clamps into the host
rail—attenuate external voltage. The low-side resistor is essential; an open or
missing low-side resistor defeats the protection. Keep it and the capacitor on
the carrier, not out in the sensor harness.

| Input | Connector signal | Series 100 kΩ | Ground 1.50 kΩ | Filter | ADC |
|---|---|---|---|---|---|
| Fuel | J2/1 | R2 | R11 | C2 | A0 |
| Oil-temperature provision | J3/1 | R3 | R12 | C3 | A1 |
| Brake-fluid switch | J4/1 | R4 | R13 | C4 | A2 |

Normal brake wiring moves from GPIO14 to A2. This is a wiring provision until
the firmware is updated; the current firmware reads only A0/A1 and uses the old
±4.096 V setting. The spare GPIO26 button is also not implemented yet. **P1.NC has no wire to the display**;
do not connect gen4 pad5/GPIO14 to the brake input. A3 is the remaining unused
analog channel. GPIO14/27/28 remain available for future digital uses.

## Excitation and power

Fuel: **3.3 V → D1 → R1 1 kΩ → FUEL → isolated sender → GND**.
Brake: **3.3 V → D2 → R7 10 kΩ → BRAKE_SW → dry reservoir switch → GND**.
The diodes' anodes face 3.3 V; their **banded cathodes face the resistors/sensors**.
They block the direct positive-fault path through the excitation resistors into
host power. They do not block negative faults.

**R14, 330 Ω 1%, ≥¼ W, connects host 3.3 V to GND.** It consumes 10 mA nominal
and drains leakage when power is off. It is part of the protection and must not
be omitted to save power. Dissipation is about 33 mW at 3.3 V, well within ¼ W.

Oil excitation R8 and its diode D3 remain empty. The Dweekiy sender's stud is
signal and body is the engine return. J3/2 stays NC. Do not create an engine-ground
strap through this board; establish the sender curve and ground offset before use.
Future oil excitation must include its correctly oriented series diode.

C1 bypasses the carrier supply; retain the ADS module's own local bypass. Reuse
the P4's 3.3 V output through the gen4 breakout. No 5 V or 12 V supply powers this
carrier. Keep ADC leads short (preferably ≤50 mm), local I²C at 100 kHz, and a
single effective pull-up pair to host 3.3 V. R9/R10 are conditional pull-up sites.

## Why the positive-voltage bound works

With 1% worst-case divider tolerances at the resistor reference temperature
(20°C for the selected Vishay fixed-film family):

`16 × 1515 / (99000 + 1515) = 0.24116 V`

Including 100 ppm/°C drift over −20..+70°C gives0.24355 V at the ADC.
The calculation also checks resistor-body temperatures up to125°C for extra
self-heating margin (see checks.json); that does not expand the P4 ambient rating.

That is below the ADS1115's **VDD + 0.3 V absolute input ceiling even when VDD=0**.
This is a non-operating fault-survival calculation, not a claim of valid unpowered
conversion. TI describes its input ESD diodes as remaining off within that boundary.
The capacitor is now on this attenuated node; it cannot charge to the external
battery voltage under the stated intact-divider conditions.

For an intentionally pessimistic settled-DC powered-off rail estimate, allocate *all* the
possible current through three 99 kΩ top resistors to the host, plus three bias
diodes leaking 50 µA each (including the future oil diode):

`I ≤ 3×(16/99000) + 3×50 µA = 0.63485 mA`

`Vhost ≤ I×333.3 Ω = 0.21160 V`

Including the same −20..+70°C resistor drift raises the rail bound to0.21347 V,
still below the0.22 V bench threshold.

Most divider current actually flows directly through the bottom resistors to
GND. This bound deliberately overestimates that which could feed the rail. It
assumes intact return, the specified reverse-leakage diode characteristics and
no other powered connection. The existing P4 need not sink that current: R14
does. Off-state backfeed is bounded, not asserted to be exactly zero.

Use **Vishay 1N4148-TAP**, or a diode with an explicitly checked equivalent
reverse-leakage specification. The cited maximum is 50 µA at 20 V/150°C; the
actual design stays below 16 V and the display's ambient range. Arbitrary
Schottky substitutions may have much larger leakage and invalidate this budget.
Verify current and voltage on the assembled board before attaching the P4.

The simple RC responds monotonically to a positive step whose entire amplitude
stays ≤16 V in the lumped model. It does not bound unknown fast overshoot,
parasitic coupling, cable inductance or automotive transients: those need physical
measurement and may require a different interface.

## P4 connection — six wires

Use the existing user FFC/gen4 breakout, not the LCD flex connector.

| Breakout pad | Carrier P1 | Function |
|---:|---|---|
| 20 | 3V3 | Device's 3.3 V supply |
| 21 | GND | Common ground |
| 6 | SDA | GPIO15 |
| 7 | SCL | GPIO16 |
| 10 | MODE | GPIO19 |
| 13 | SPARE | GPIO26 |

P1.NC is vacant. U1 follows ADC printed labels; ADDR→GND selects 0x48, ALRT unused.
Mode/spare buttons still use their 1 kΩ series resistors and the P4 internal
pull-ups. Those short local button wires are not part of the field-fault rating.
Brightness/replay remain available on gen4 pads11/12 or their existing H4 pins.
H4 remains available for a separately verified, level-adapted ECU serial interface.

## Measurement and firmware tradeoffs

Set A0/A1/A2 to **±0.256 V PGA**, 128 SPS single-shot, and wait for conversion
ready. One count is 7.8125 µV. The older ±4.096 V scaling and all prior raw-count
calibrations are invalid for this circuit. Do not enable the oil channel yet.

At an assumed 2.6 V after the fuel diode, a nominal model including ADC loading
predicts about34 counts at7 Ω,157 at33 Ω,446 at100 Ω and486 at110 Ω. Actual
readings differ with diode drop, temperature, component tolerance and the sender.
At128 SPS TI gives about7.81 µV RMS noise typically at this gain; average readings
and calibrate actual fuel quantities. This is appropriate to an indicative fuel
gauge, not a claimed precision measurement. Verify cold and warm behavior before
relying on a low-fuel warning. The diode's forward drop is an added temperature
error; this design does not compensate it electronically.

Brake closed/low fluid is near zero; open/normal is roughly36 mV (about4600 counts).
Measure both real states and verify the actual contact works at approximately
0.27 mA excitation. Implement debounce/hysteresis and out-of-range indication
from A2, independently of whether fuel/oil calibration is populated. A broken wire
still reads open and is not detected as low fluid. Do not drive/read GPIO14 as the
brake digital input. A3 stays spare and unprotected until its own input network is
added. No firmware is modified by this hardware design.

## Staged validation before use

1. Unpowered, check every jumper and the three divider values, both diode directions,
   R14 and all grounds. Confirm no connection on P1.NC or J3/2. Verify the FFC pad map.
2. With the P4, ECU and actual vehicle sensors disconnected, use a current-limited
   3.3 V bench supply. Confirm the 330 Ω bleed current and all three input nodes.
   Use measured resistor substitutes for fuel and open/short substitutes for brake.
3. Use a 3.3 V I²C diagnostic with raw reads at the specified PGA; default firmware
   needs adaptation and cannot perform this test merely by plugging in the board.
4. Remove ALL sensor/dummy loads. Apply a current-limited positive test voltage
   in stages (5,12,14.4,16 V) to ONE signal at a time on the standalone carrier.
   Measure the ADC pin and host rail. Powered ADC pin should match the divider
   near0.236 V at16 V (worst case calculated0.2412 V).
5. After single-input checks, test all three signal inputs at+16 V simultaneously
   on the standalone board if validating the aggregate bound stated above.
   Repeat with the host supply disconnected/floating and the diagnostic controller
   detached, so neither can hide backfeed. Confirm ADC pins ≤0.25 V and host rail
   ≤0.22 V at16 V after stored supply charge has decayed. Measure any overshoot with appropriate equipment before treating
   fast positive events as tested. Never apply negative voltage or a load-dump pulse.
6. Only after standalone checks pass, connect the P4 and perform normal tests.
   Keep fuel isolated from OEM gauge/PCM excitation and brake isolated from powered
   lamp wiring. Leave oil unplugged until its calibration/grounding are established.

No bench measurements, physical fit or vehicle fault tests have been performed
by the assistant. The component placement and calculations are independently reviewed.

## Primary sources

- [TI ADS1115 input limits, gain and noise](https://www.ti.com/lit/ds/symlink/ads1115.pdf)
- [Vishay 1N4148 reverse leakage](https://www.vishay.com/docs/81857/1n4148.pdf)
- [4D FFC pinout](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/#30-way-ffc-interface-pinout)
- [gen4 breakout](https://resources.4dsystems.com.au/datasheets/accessories/gen4-Breakout/)
