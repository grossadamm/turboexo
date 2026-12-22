# P4 sensor carrier — Rev B electrical design

Rev B replaces the unprotected Rev A/A1 circuit. The **hand-soldered physical
build is now defined**: start with [START-HERE.md](START-HERE.md), the
[hole-by-hole guide](build/assembly.md), and [exact parts](PARTS.md).
It uses one RE200-LF perfboard, a cabled male H4 header, and specified chip adapters.
The electrical fault tests remain to be performed; soldering the bench prototype
and qualifying it for vehicle use are separate steps. Previous circuits are
preserved under `archive/revA1/`; do not combine their wiring/calibration with B.

## Included inputs

- Fuel level on ADS1115 A0; oil-temperature provision on A1.
- Two spare **0–5 V analog** inputs on A2/A3; no sensor power output on these connectors.
- Brake-fluid switch plus two spare **dry-contact** vehicle inputs.
- Mode and spare local buttons, plus the existing brightness and replay buttons.
- UART access at 3.3 V logic levels; ECU translation remains external.

![Circuit connection sheets](schematic.svg)

The full component/pin manifest is [netlist.json](netlist.json). Each named net
connects all listed endpoints; `NC` means individually unconnected. Semiconductor
numbers refer to the exact package, not a generic breakout's header order.

## Protection boundary

Design target: **one vehicle-input SIGNAL terminal at a time at −24 through
+24 V DC relative to an intact GND return, with power on or off**. Normal analog
operation is 0–5 V; normal digital operation is an isolated dry switch to return.
±24 V is a design/bench-test target, not a verified rating. This is not an ISO
7637/16750 load-dump, ESD, whole-harness, or ground-pin battery-fault qualification.
Ground pins remain direct connections: putting battery voltage on one shorts it
to the system ground. Local button and UART headers do not have this fault rating.

Use only the display's existing power buses. H4 does not regulate5 V: it taps
the externally supplied display bus. The H1 input diode can drop0.2–0.3 V,
so nominal5.0 V at H1 does not establish4.75 V at H4. Measure H4 under full
display/contact load in the selected supply mode. Design rail requirements: HOST_3V3 target 3.135–3.465 V;
HOST_5V target **4.75–5.25 V**. The host's wider permissible supply range does not
establish reliable optical contact sensing below this design's 4.75 V minimum.
MAX4712 single-supply characterization covers 2.7–3.6 V; brownout below that must
be tested, not treated as specified normal operation.

## Pin map and grounding

J1 is the 2×15 **male** header on the carrier. A short female-ended, pin-for-pin
cable connects J1/N to P4 H4/N. The carrier does not stack on the display.

| Connection | P4 H4 pin | GPIO/net |
|---|---:|---|
| Ground | 3, 4 | GND |
| Wetting power, tap only | 1, 2 | HOST_5V |
| External I²C | 25, 26 | GPIO15 SDA / GPIO16 SCL |
| Brake-fluid input | 28 | GPIO14 |
| Spare digital 1 / 2 | 17, 18 | GPIO27 / GPIO28 |
| Mode / spare button | 21, 20 | GPIO19 / GPIO26 |
| Brightness / replay button | 22, 19 | GPIO20 / GPIO21 |
| UART transmit / receive | 23, 24 | GPIO17 / GPIO18, relative to P4 |

All remaining J1 contacts are NC. GPIO26–28 have no conflicting peripheral in
the examined 4D rev1.4 schematic; verify the purchased PCB/accessories as well.

J5/1 connects to **user FFC pin20, host 3.3 V** through a passive gen4-Breakout;
J5/2 connects to user FFC pin21 GND. Use the 30-way 0.5 mm Type B cable and
verify numbering by continuity before power. This is not the display flex cable.
H4's 5 V pins are now used only to source the optical-input wetting current.
**Never attach a bench supply to J1/J5 while either host harness is connected.**
H4 bypasses the display power selector. For standalone testing only, with BOTH
the H4 cable and J5 host-power lead physically removed, connect current-limited
+5 V to J1/1–2, +3.3 V to J5/1, and the common supply return to J1/3–4 or
J5/2. Those ground points are connected on the carrier. Check polarity with a
meter before turning on either supply; never join two live 3.3 V sources.

Keep low-current ADC return routing separate from optical clamp/fault return
routing until they join the carrier's supply-ground entry. Do not route input
fault current through ADC ground traces. All grounds are electrically common;
optocouplers separate signal conduction but do not provide system galvanic isolation.
Keep sensor pairs together, I²C short and local, and fault resistors away from
ADC/reference parts. Use labelled, mechanically retained connectors and board support. The selected
basic headers are unkeyed; do not assume their housings prevent reversal.

Oil's single stud is J3/1, **J3/2 NC**. No added engine-to-carrier ground strap.
Leave oil unplugged until sender characterization and engine-to-display ground
measurements justify its interface. A body-ground sender may ultimately need a
protected differential/reference-aware interface or a two-terminal isolated sender.
Fuel return must be isolated from pump current and remaining OEM powered circuits;
removing the old gauge alone is insufficient evidence of isolation.

## Analog input cell — four identical sensing paths

For each channel n=0..3:

1. Connector pin1 RAWn → RA[n] **20.0 kΩ, 0.1%, 0.25 W** → SENSEn.
2. SENSEn → RB[n] **10.0 kΩ, 0.1%, 0.25 W** → GND; CA[n] **100 nF,
   X7R, 25 V** from SENSEn to GND.
3. SENSEn → the **NO** pin of U2 MAX4712 → its **COM** pin → RC[n]
   **1.00 kΩ, 1%** → ADCn. Do not reverse NO/COM: fault protection is asymmetric.
4. ADCn → RD[n] **1 MΩ** → GND; ADCn goes to U1 A[n]. No capacitor
   is fitted on ADCn or COM: this avoids a stored-charge source directly on an
   unpowered ADC input. Filtering stays ahead of the fault switch at SENSEn.
   RD provides a defined discharge path when the switch is off.

U2 is **MAX4712ESE+**, narrow SOIC16 on a correctly mapped adapter or PCB.
MAX4711 has opposite switch logic and is not a substitution. U2 pins:

| Function | Pins/nets |
|---|---|
| V+, four enables | 13, 1, 16, 9, 8 → HOST_3V3 |
| V−, GND | 4, 5 → GND |
| Channel0 NO/COM | 3 SENSE0 / 2 COM0 |
| Channel1 NO/COM | 14 SENSE1 / 15 COM1 |
| Channel2 NO/COM | 11 SENSE2 / 10 COM2 |
| Channel3 NO/COM | 6 SENSE3 / 7 COM3 |
| Unused | 12 NC |

The divider scales 5 V to approximately 1.667 V before loading. At ±24 V with
0.1% divider tolerances, the unloaded divider reaches **±8.011 V**. Switch
fault leakage also matters:5 µA through the approximately6.67 kΩ source
resistance adds up to about33 mV in the adverse direction at that specified
test condition. The approximately8.044 V result is
inside MAX4712's fault limits at a 3.6 V supply (negative boundary −8.4 V,
positive +12 V), and its ±12 V powered-off range. These are steady-state bounds.
The 3 V fault-response figure is typical, not a guaranteed maximum; CA slows
edges but do not eliminate the required fault-edge and brownout scope tests.
Positive fault clamps COM toward the positive supply; negative fault toward ground;
with power absent the switch is off. A negative fault may resemble a valid zero.
Protection is not complete fault identification.

U1 ADS1115 breakout: VDD=HOST_3V3, GND/ADDR=GND, SDA/SCL to GPIO15/16,
ALRT NC, A0–A3 ADC0–ADC3, address0x48. Verify actual chip VDD and breakout pulls;
a VIN module with an unknown onboard regulator is not automatically compatible.

## Fuel excitation: ground shunt, separate from the sensing path

Only channel0's bias cell is populated in this revision. The former direct
HOST_3V3-to-sender resistor is removed.

HOST_3V3 → DB0 **BAS116, anode to host / cathode toward RF0** → RF0
**100 Ω, 1%, 0.5 W** → BIAS0. UB0 **TLVH431AILPR** TO92 pin1 cathode →
BIAS0; pin2 anode → GND; pin3 REF connects to BIAS0 through RR0 **33 kΩ**.
DN0 **BAT54**, anode GND / cathode BIAS0, limits negative excursion. DZ0
**1N5231B**, anode GND / cathode BIAS0, is a passive backup positive clamp
while the shunt starts. Its band is the cathode. RE0
**1.00 kΩ, 1%, 2 W flameproof** goes from BIAS0 to RAW0.

BIAS0 is approximately 1.24 V plus the REF-current drop across RR0. The 33 kΩ
resistor limits reverse REF current during negative faults; its voltage error
must be included in measured calibration. Do not add a capacitor directly across
UB0: use TI's no-load-capacitance stable configuration and verify actual stability.
The backup Zener is not a second voltage reference; normal BIAS0 is far below
its breakdown. Verify its startup clamp peak stays below TLVH431's20 V limit
and verify reference stability with its parasitic capacitance. At25°C the
1N5231B is specified5.1 V±5% at20 mA. At5.355 V, a24 V field fault can
supply only18.83 mA through990 Ω, giving a static load-line bound below5.355 V
at that condition. That bound does not prove fast-edge or temperature behavior.
A positive field fault drives current into the ground shunt; DB0 blocks the
sustained bias-to-host path. BIAS0 may be energized by a fault while the host is
off, which is why the sense path needs its own powered-off switch protection.

At +24 V, fuel excitation fault current is approximately (24−1.24)/1k =22.8 mA.
Conservatively ignoring DB0's forward drop, the host can add about23 mA: total
shunt current remains below TLVH431's 70 mA operating ceiling. At −24 V, the
1 kΩ branch limits current to roughly25 mA when powered; the reference collapses
and the measurement is invalid. DN0 shunts negative current to ground when off. DB0 only reverse-blocks
positive faults: under a negative fault it can conduct forward from a floating
host rail toward BIAS0. Its silicon junction versus the Schottky clamp is
expected to keep this small, but no guaranteed forward-drop separation is claimed.
**Negative HOST_3V3 excursion is an open qualification item**, not a proven
zero-backfeed result. Measure REF/cathode currents and host voltage before release.
The 2 W resistor is selected for fault dissipation, not just normal sensor current.

The generator provides separate **complete** bias cells for channels1–3, all DNP:
DB/RF/UB/RR/DN/DZ/RE. Do not populate just a resistor from a signal to HOST_3V3 or
share BIAS0 across sensors. Active 0–5 V sensors use no bias cell. Future resistive
sensors require their own excitation/thermal/current budget; no universal sensor
curve or resistor value is asserted. Oil remains disconnected.

## Vehicle dry-contact cells — brake and two spares

Replicate for J4 BRAKE, J9 DIG1 and J10 DIG2. Pin1 is SW, pin2 GND.

HOST_5V → DS **BAS116 (A→K)** → RS **330 Ω, 1%, 0.5 W** → optocoupler
UO **TLP383 GB rank** LED pin1 anode; LED pin3 cathode is node X.
X → RT **1.00 kΩ, 1%, 2 W flameproof** → DT **BAS116 (A→K toward SW)** → SW.
External isolated switch closes SW to pin2 GND.

- DG **BAT54**: anode GND, cathode X, for negative-signal fault current.
- DR **BAS116**: anode X, cathode LED pin1, for LED reverse protection.
- UO collector pin6 → GPIO; emitter pin4 → GND.
- RP **13 kΩ, 1%** from GPIO to HOST_3V3; no collector capacitor.

BAS116 and BAT54 are SOT23 single diodes: **pin1 A, pin3 K, pin2 NC**.
TLP383 SO6L has physical pin numbers1,3,4,6; a generic 4-pin DIP socket does not
match. Use a correctly mapped adapter or assembled front-end PCB. The **GB rank
is required**, not an unspecified optocoupler substitution.

With 4.75 V minimum and 25°C diode bounds evaluated at1 mA (0.9/0.9 V) and LED upper bound1.45 V,
the remaining1.50 V exceeds1.3433 V across the worst-case1.3433 kΩ series
resistance at1 mA. Thus at least1 mA is supported with up to about156 Ω
additional contact/lead resistance at those conditions; no exact1.1 mA
minimum is asserted from diode bounds specified only at1 mA.
The GB saturated-CTR specification supports the13 kΩ pull-up at that test point.
At −24 V, RT dissipation is bounded by24²/990 =0.582 W, neglecting diode drops;
DG supplies the remainder of the fault current after the wetting branch. RS limits LED current even during that fault.
At +24 V the terminal diode reverse-blocks. Hot leakage, cold forward voltages,
actual contact behavior and power-off rail voltages must be measured across the
intended display environment (target −20..+70°C); room-temperature arithmetic
alone does not establish an environmental rating.

Closed contact → LOW, open → HIGH. Broken wire reads HIGH; negative voltage
fault may read LOW. These are not 12 V logic inputs and do not diagnose every fault.

## Local buttons and UART

J11 mode(GPIO19), J12 spare(GPIO26), J13 brightness(GPIO20), J14 replay(GPIO21).
Each: HOST_3V3 →10 kΩ→GPIO→1 kΩ→connector pin1; switch to pin2 GND.
No filter capacitor: require50 ms software debounce, avoiding a capacitor that
holds GPIO voltage after power removal. Current firmware uses30 ms and enables
internal pulls; the new spare button is not implemented. Nominal closed input0.30 V.
The firmware adaptation must disable internal pulls and apply the intended debounce. Keep leads
short within the dash; these connectors are not for vehicle-voltage signals.

J6 is now a **3-pin UART-only** connector: 1=P4 TX17, 2=P4 RX18, 3=GND.
This deliberately replaces A1's six-pin combined access header; no old harness
can be carried over by position. No5 V pin. Use a verified5↔3.3 V ECU interface
with powered-off isolation; leaving an ECU on can otherwise backfeed the P4.

## Supply parts and current budget

100 nF at U1 and U2, plus1 µF local HOST_3V3 bulk. HOST_3V3→680 Ω→GND bleed
provides a defined discharge/sink load (~4.85 mA at3.3 V); it is not a general
power-rail overvoltage clamp. HOST_5V→10 kΩ→GND bleed drains diode leakage.
One effective SDA/SCL pull-up pair2.2–4.7 kΩ to HOST_3V3, conditional on the
breakout's existing parts; bus100 kHz. Verify rise time and LOW level.

With only the fuel bias fitted, reserve **70 mA at host3.3 V** and **50 mA at5 V**
for this carrier including a single signal fault. These are design allocations,
not measured draw. Adding bias cells requires a fresh rail/fault/thermal budget.
The host display's own consumption is separate. H4 is a source tap only, not a
new power-input socket. Confirm the selected display supply's current margin.

## BOM and assembly scope

The 103-position netlist includes21 unpopulated optional bias parts and two
conditional I²C resistors. Read fitted/DNP status per component. Resistors are
1% unless the analog divider states0.1%; ordinary signal resistors≥0.25 W,
RF≥0.5 W, RS≥0.5 W, RE/RT2 W flameproof. Capacitors X7R, ratings above.

| Parts | Base fitted quantity | Selection |
|---|---:|---|
| U1 | 1 | Existing verified ADS1115 breakout |
| U2 | 1 | MAX4712ESE+ SOIC16, mapped adapter/PCB |
| UB0 | 1 | TLVH431AILPR TO92; pins verified against TI drawing |
| UO0–2 | 3 | TLP383 GB rank SO6L; mapped adapter/PCB |
| BAS116 | 10 | DB0 plus DS/DR/DT for3 optical cells |
| BAT54 | 4 | DN0 plus DG0–2 |
| 1N5231B | 1 | DZ0 backup clamp, axial DO35 |
| J1 | 1 | Harwin M20-9981546 2×15 male, cable connected |
| J2–J5,J7–J14 | 12 | Harwin M20-9990246 and M20-1060200 housing; unkeyed |
| J6 | 1 | Harwin M20-9990346 / M20-1060300; 3.3 V UART, unkeyed |
| FFC access | 1 | gen4-Breakout with30-way0.5 mm Type B cable |

The physical placement, adapter mapping, both viewing directions and wire list
are in [build/assembly.md](build/assembly.md). First dry-fit the specified parts
as a construction step; do not substitute an adapter based on pin count alone.
The host header is unkeyed and includes live 5 V: mark and mechanically retain
the correct mating position, then verify the cable by continuity before power.

## Firmware changes required — not applied here

- Keep I²C1 GPIO15/16, address0x48, single-shot128 SPS; wait for conversion-ready.
- A0 fuel uses **±0.512 V** PGA after new divider/bias, not the previous±4.096 V.
  A2/A3 voltage inputs use **±2.048 V**. A1 remains disabled until characterized.
- Add explicit pin whitelist14,15,16,17,18,19,20,21,26,27,28 rather than extending
  the old15–21 numeric-range assumption blindly. Keep spare actions unassigned.
- Implement GPIO14 BRAKE as an active-low input using its external pull-up,
  debounce and a brake-fluid warning/display path. The current firmware does
  not implement this input. Leave GPIO27/28 unassigned or input-only until their
  functions are specified; do not drive a fitted optical collector as an output.
- Add raw diagnostic mode independent of calibration, plus per-channel gain and
  calibration. Existing default firmware cannot initialize ADS with empty profiles.
- Count-to-voltage/resistance must include divider loading,1 MΩ discharge, MAX
  resistance and ADC PGA-dependent impedance. Use measured end-to-end calibration.
- Do not treat open/short/fault saturations as real calibration endpoints.
  Negative faults can overlap valid zero; software cannot infer all faults from ADC alone.

At nominal1.24 V and ignoring loading, fuel7 Ω gives2.87 mV at A0;110 Ω gives
40.96 mV. At±0.512 V these are roughly184 and2622 counts. A nominal loaded
model gives about2568 counts at110 Ω and about25,100 counts open; open does
not saturate this PGA setting. These are model predictions, not acceptance limits. Real ADC loading at
that gain is material (~1–2% scale with this source resistance); these numbers
are test predictions, not installed calibration. Original1 kΩ/3.3 V profiles
are invalid for B. Both spare voltage channels normally span0..about1.667 V at ADC.

## Bench qualification before vehicle use

1. Unpowered full continuity/polarity/NC/adapter-pin audit; verify FFC20/21 and
   J1 mapping. Confirm no ground connection on J3/2. Inspect joint access and spacing.
2. Disconnect all real senders, sensors, switches AND bench dummy loads for fault testing: protection
   of the electronics does not protect a sender or closed switch connected in
   parallel with an imposed fault. First power without P4/ECU attached: use current-limited regulated supplies
   emulating host rails and a common ground. Measure supply current, reference
   stability and all input nodes; use dummy passive resistors/switches only.
3. Use a standalone ADC diagnostic controller at the same3.3 V, never a5 V I²C
   adapter. Test fuel7/33/110 Ω/open/short, spare0/2.5/5 V, all button/contact states.
4. On the standalone front end, apply one signal fault at a time using a bounded,
   current-limited lab source; begin with slow ramps. Scope external signal, SENSE,
   COM, ADC, reference, host rails and opto output at ±12/±18/±24 V, powered/off.
   Test the unpowered case both with rails held at0 V and with supply sources
   disconnected/floating and only the carrier bleeds present. Detach the diagnostic
   controller too: a fixture that sinks current can hide phantom powering.
   Check diode/reference pin currents and resistor temperatures, not just surviving
   function. Never do first fault tests on the P4. Verify input pins stay within
   their supply-related limits and no phantom host powering occurs.
5. Test fault edges, startup/shutdown, brownout, and rail collapse with worst-case
   charged capacitors. MAX's typical response time is not a guaranteed bound.
   Observe COM relative to the MAX4712's actual local V+ and each ADC input
   relative to the ADS1115's actual VDD. Bound MAX COM-to-supply clamp current
   with a normal 5 V analog input and with a fault already applied: the SENSE
   capacitor may feed that path before the switch opens; downstream RC does
   not limit the MAX's own clamp current.
   Verify optical closure/leakage from4.75 V at cold through5.25 V at hot.
6. Only after those pass, connect host and repeat normal supply/reset/ADC tests,
   then evaluate installed grounds and noise without creating extra chassis paths.
   Oil remains blocked until its interface and calibration are established.

## Primary sources

- [4D P4 documentation](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/)
  and [rev1.4 schematic](https://resources.4dsystems.com.au/datasheets/esp32p4/pdf/ESP32-P4-Schematic-REV1.4.pdf)
- [gen4-Breakout](https://resources.4dsystems.com.au/datasheets/accessories/gen4-Breakout/)
- [MAX4711/12/13 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX4711-MAX4713.pdf)
- [TLVH431A datasheet](https://www.ti.com/lit/ds/symlink/tlvh431a.pdf)
- [ADS1115 datasheet](https://www.ti.com/lit/ds/symlink/ads1115.pdf)
- [TLP383 product/datasheet](https://toshiba.semicon-storage.com/us/semiconductor/product/isolators-solid-state-relays/detail.TLP383.html)
- [1N5231B](https://www.vishay.com/docs/85588/1n5221.pdf)
- [BAS116](https://assets.nexperia.com/documents/data-sheet/BAS116.pdf)
  and [BAT54](https://assets.nexperia.com/documents/data-sheet/BAT54.pdf)

Prior sensor identity and physical build evidence remain in the original project
`/Users/adamgross/TunerStudioProjects/TurboExo/docs/REFERENCE.md` and
`docs/hardware/ads1115/BUILD_STATUS.md`. No ECU tune or active firmware changed.
