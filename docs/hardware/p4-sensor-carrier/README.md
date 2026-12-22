# Rev E2 — optimized hand-soldered carrier

**Rev E2 restores a physical 1×7 P1 header for the ESP32-P4 harness.** The D2
electrical circuit and component values are unchanged. U1 stays at its existing
ADC socket position. The current assembly guide lists the revised internal
jumpers and joins; the display harness now disconnects at P1.

Build the three sensor lanes with series parts beside each other, grounded ends
on the shared ground spine, and short joins made from component tails or clipped
scrap leads. Use the printed Rev E2 hole coordinates and wire identifiers. The current
coordinates and bend paths are in the assembly guide.

Use the labelled3V3 solder pad and H4 header. There is still no ribbon or breakout.
Fuel keeps its vehicle ground with J2/2 unused; brake return remains through R15.
The shared-ground installation and electrical commissioning requirements remain.

[Build guide](build/assembly.md) · [Parts](PARTS.md) · [Review](REVIEW.md)

## Exactly what it targets

Calculated protection envelope: **0 to +16 V on the fuel, oil or brake SIGNAL
terminal, relative to an intact carrier ground**, whether the P4 is on or off.
This covers a bounded positive 12 V-wire contact; it is not an automotive transient
certification. The ADC branches are protected in this model. The fuel sender keeps its existing
vehicle-ground connection; **only its signal goes to J2/1, and J2/2 is unused**.
The brake return reaches carrier ground only through R15. These changes remove
the added low-resistance sensor-return path through the carrier ground lead.

They do not protect the rest of the vehicle harness or a sensor/switch in parallel
with a fault. A fault may still drive substantial current through the sender's
existing chassis return, or a chassis-bonded brake switch. Disconnect actual
sensors/switches for fault tests. External chassis disturbances remain outside the
isolated carrier calculation.

**Not covered:** negative-voltage faults, spikes above +16 V, load dump, standardized
ESD, battery voltage on a ground pin, wrong pad/header wiring, or a failed/open protection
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
do not connect H4 pin28/GPIO14 to the brake input. A3 is the remaining unused
analog channel. GPIO14/27/28 remain available for future digital uses.

## Excitation and power

Fuel: **3.3 V → D1 → R1 1 kΩ → FUEL → existing grounded sender → vehicle ground**.
No second wire connects that sender ground to the carrier. J2/2 stays NC.
Brake: **3.3 V → D2 → R7 10 kΩ → BRAKE_SW → dry reservoir switch → J4/2
BRAKE_RETURN → R15 2.20 kΩ → carrier GND**. R15 is not a jumper.
Use a 1% metal-film resistor, ≤100 ppm/°C, ≥¼ W with adequate derating; the
selected Vishay MRS16000C2201FCT00 is rated0.4 W at70°C. At+16 V its
carrier-return branch is bounded by7.43 mA and0.1188 W including the conservative
resistance/temperature corner. That is not a bound on fault current through any
separate chassis bond on the actual switch.
The diodes' anodes face 3.3 V; their **banded cathodes face the resistors/sensors**.
They block the direct positive-fault path through the excitation resistors into
host power. They do not block negative faults.

**R14, 330 Ω 1%, ≥¼ W, connects host 3.3 V to GND.** It consumes 10 mA nominal
and drains leakage when power is off. It is part of the protection and must not
be omitted to save power. Dissipation is about 33 mW at 3.3 V, well within ¼ W.

Oil excitation R8 is provisionally 2.20 kΩ, 1%, ≥¼ W; fit it and D3 (1N4148-TAP). The Dweekiy sender's stud is
signal and body is the engine return. J3/2 stays NC. Do not create an engine-ground
strap through this board; establish the sender curve and ground offset before use.
D3’s band faces R8. The hardware is populated; oil-temperature conversion still requires calibration.

C1 bypasses the carrier supply; retain the ADS module's own local bypass. Reuse
the P4's labelled3V3 OUTPUT solder pad. No 5 V or 12 V supply powers this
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

## P4 connection — removable P1 harness

Use [CONNECTIONS.md](CONNECTIONS.md) for identification, routing and soldering.

| Display connection | Carrier P1 | Function |
|---|---|---|
| Labelled3V3 OUTPUT solder pad | 3V3 | Device's3.3 V supply |
| H4 pin3 | GND | Shared ground |
| H4 pin25 / GPIO15 | SDA | I²C data |
| H4 pin26 / GPIO16 | SCL | I²C clock |
| H4 pin21 / GPIO19 | MODE | Mode button |
| H4 pin20 / GPIO26 | SPARE | Spare button |

P1.NC has no harness wire and stays electrically isolated. H4/20 is not the old FFC power pin20: never connect it to P1.3V3.
H4 pins1/2 are5 V and unused here. U1 follows ADC labels; ADDR→GND selects0x48,
ALRT unused. Mode/spare buttons still use their1 kΩ series resistors and internal
pull-ups. Brightness/replay remain available on H4/22 and H4/19 (GPIO20/21).
UART remains available on H4/23–24 (GPIO17/18) for a separately verified interface.

## Shared-ground installation — SG2

**Use the explicit shared-ground plan in [GROUNDING.md](GROUNDING.md).**
The selected vehicle USB-C supply is regulated and non-isolated, with its input
negative and output electrical ground common. Its input negative joins the existing
vehicle ground network. The path continues through USB electrical GND → P4 GND →
H4 pin3 → P1.GND → carrier ground bus → ADS1115 GND. The sender retains
its existing vehicle-ground connection. No ground is added through J2/2.

Heavy-load returns stay on their separate vehicle power wiring. J4/2 remains
limited by R15, and J3/2 remains NC. This external-wiring requirement does not change the electrical circuit.
P1 is now a contiguous seven-pin header; follow the Rev E2 connection map.

**The board is approved to solder as a bench prototype after normal part/orientation dry fit.** Ground
continuity and load-dependent voltage-drop measurements are post-assembly
commissioning checks. A shared reference does not guarantee zero voltage drop;
large/variable offset can still require correcting the installation or measurement
interface before using fuel readings. USB cable/supply wiring is not certified by
this circuit review. See GROUNDING.md for the ordered checks and power-source rules.

Check the brake harness return's chassis continuity during installation; the fuel
answer does not establish brake wiring. Never parallel our bias with a powered
OEM warning/lamp feed, and preserve an independent warning if present.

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

For an isolated brake switch with the new2.2 kΩ return, closed/low fluid is
nominally about7 mV and open about36–38 mV. If its return is already chassis-bonded,
closed may instead be near zero, depending on reference offset. Measure both real
states and contact behavior at the actual low current (about0.23 mA nominal).
Configure A2 debounce/hysteresis and out-of-range indication independently of
fuel/oil calibration. Initial15/25 mV closed/open thresholds are only bench candidates;
validate them on the actual two states and temperatures. A broken wire still reads
open. Do not drive/read GPIO14 as the brake digital input. A3 stays spare and unprotected until its own input network is
added. No firmware is modified by this hardware design.

## Staged validation before use

1. Unpowered, check every jumper and the three divider values, both diode directions,
   R14/R15 and all grounds. Confirm no connection on P1.NC, J2/2 or J3/2.
   With the harness unplugged, J4/2 to carrier GND must measure approximately2.2 kΩ,
   not continuity/zero ohms. Verify the 3V3 pad and H4 map in CONNECTIONS.md.
2. With the P4, ECU and actual vehicle sensors disconnected, use a current-limited
   3.3 V bench supply. Confirm the 330 Ω bleed current and all three input nodes.
   For the standalone normal-input fuel test, connect the substitute between
   J2/1 and fixture ground/P1.GND—not unused J2/2. Use open/short substitutes
   for brake only through its R15-limited return. See GROUNDING.md for the distinct
   installed full-endpoint test using actual sender-side ground.
3. Use a 3.3 V I²C diagnostic with raw reads at the specified PGA; default firmware
   needs adaptation and cannot perform this test merely by plugging in the board.
4. Remove ALL sensor/dummy loads. Apply a current-limited positive test voltage
   in stages (5,12,14.4,16 V) to ONE signal at a time on the standalone carrier.
   Measure the ADC pin and host rail. Powered ADC pin should match the divider
   near0.236 V at16 V (initial-tolerance worst case calculated0.2412 V at the20°C resistor reference).
5. Separately test the limited brake return with a current-limited source from
   J4/2 to carrier GND, or an explicitly isolated temporary jumper from J4/1 to
   J4/2. There must be no vehicle, grounded switch or direct J4/2-to-GND jumper.
   At16 V, the R15 branch should stay below7.5 mA. The complete closed-loop input
   current also includes the divider and diode leakage; do not confuse it with
   the R15-only limit.
   After single-input checks, test all three signal inputs at+16 V simultaneously
   on the standalone board if validating the aggregate bound stated above.
   Repeat with the host supply disconnected/floating and the diagnostic controller
   detached, so neither can hide backfeed. Confirm ADC pins ≤0.25 V and host rail
   ≤0.22 V at16 V after stored supply charge has decayed. Measure any overshoot with appropriate equipment before treating
   fast positive events as tested. Never apply negative voltage or a load-dump pulse.
6. Only after standalone checks pass, connect the P4 and perform normal tests.
   Keep fuel signal isolated from OEM gauge/PCM excitation while preserving its
   confirmed vehicle ground, and keep brake isolated from powered
   lamp wiring. Leave oil unplugged until its calibration/grounding are established.

No bench measurements, physical fit or vehicle fault tests have been performed
by the assistant. The component placement and calculations are independently reviewed.

## Primary sources

- [TI ADS1115 input limits, gain and noise](https://www.ti.com/lit/ds/symlink/ads1115.pdf)
- [Vishay 1N4148 reverse leakage](https://www.vishay.com/docs/81857/1n4148.pdf)
- [4D H4 pinout and 3.3 V pad specification](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/)


## Existing ADC socket

The user confirms the female ADC headers are soldered. Preserve them. The Rev E2 coordinate map has U1 at C26R2–C26R11. The ADC socket position is retained while the P1 connector and its routes are revised; it does not certify actual module clearance or solder joints. No ADC harness or replacement male header is prescribed. Dry-fit the ADC module and the P1 header with its mating connector before final assembly.
