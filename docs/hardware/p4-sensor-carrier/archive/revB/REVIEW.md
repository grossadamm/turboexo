# Rev B design review — 2026-11-19

## Additional two-agent build review — 2026-11-20

At the user's request, two new independent read-only reviews examined the final
soldering package: electrical/power behavior and physical assembly. **Neither
found a new electrical endpoint, polarity, or placement error that prevents a
standalone bench build.** The review did find concrete procurement/instruction
gaps, corrected in the delivered files:

- Fixed the broken AN0002 URL to the working Proto Advantage manufacturer PDF.
- Specified the PA0005/IPC0142 purchase options: Unassembled, Pins Included,
  Machine Pin (MPH100IMP40M-G-V-SM), with alignment spacer.
- Added two four-packs of Artekit boards and 14 Harwin M20-9990446 strips.
  Clarified the two-board stack: collar between boards, 3 mm tails UP through
  the adapter, 6.1 mm posts DOWN through the perfboard. A 3 mm tail through
  both boards would leave insufficient soldering length.
- Removed implied reverse-proof keying. The specified headers are marked,
  retained, unkeyed bench connections. Test the disconnected cable's complete
  30-pin N-to-N map and absence of cross-shorts, then inspect seating/orientation
  before power. Label and retain J5 separately from field plugs.
- Clarified the isolated bench-supply fixture and prohibited connecting those
  supplies while either host harness is attached.
- Added the missing GPIO14 brake-input firmware handoff and explicit input-only
  status of the unassigned digital spares. No firmware was changed.
- Made the brownout test explicit about local MAX COM/V+ clamp current and
  ADC-pin/VDD limits, not just the ADC's downstream resistor. This remains a
  qualification measurement, not a newly demonstrated failure.

The assembly reviewer independently matched all 285 occupied/tap coordinates,
all 175 wire-list entries and the viewer data. Reproducibility and independent
net checks pass after corrections, for all four I²C pull-up populations. No
circuit topology or hole coordinates changed in this review. No hardware was
built or tested; dry-fitting, joint inspection and fault/vehicle qualification
remain construction and test work, not results asserted by this review.


**Disposition: the controlled bench-prototype soldering layout is now supplied
and independently checked.** Use [START-HERE.md](START-HERE.md) and
[build/assembly.md](build/assembly.md). The electrical circuit is not yet qualified
for vehicle hookup. No hardware was physically built or fault-tested. Rev A/A1
remain historical in `archive/revA1/`.

### Physical-build review addendum

The new build uses one RE200-LF, with specified adapter footprints, a cabled male
J1 header, both board views, and all numbered wire endpoints. An independent
reviewer verified the output data and primary package/adapter drawings. The review
caught two actual assembly mistakes, both corrected before delivery:

- TLVH431AILPR flat-face direction is **toward R01**, with pins 1/2/3 at
  C12R36/C13R36/C14R36. The previous direction would have swapped pins 1 and 3.
- PA0005 and IPC0142 take manufacturer-supplied **SMT pin strips underneath**;
  the Artekit adapters use ordinary through-hole pin strips. The assembly guide
  now distinguishes them and links AN0002.

Generator checks and a separate emitted-data checker pass for every pull-up
population: 52 connected nets, 58 isolated NC endpoints, no hole reuse, at most
two conductors per pad, and minimum modeled body gap 1.08 mm. Axial lead-to-body
clearance is also checked. SVG and interactive views preserve fixed coordinates
when mirrored. The selected cable/header dimensions are compatible on paper;
actual fit and continuity are normal construction checks, not fabricated results.


Two independent agents researched analog and digital protection alternatives.
Two further independent reviewers checked the resulting files against the
manufacturer data, including fault paths and numerical assumptions. The main
agent integrated corrections and ran the generated-net and DC arithmetic checks.

## Implemented and checked

- Four ADC paths: fuel, oil provision, and two 0–5 V spares. Dividers feed the
  protected NO side of MAX4712; COM feeds ADS1115. All source/drain/power/control
  pin assignments match the exact SOIC16 part. Ground-referenced low fuel signals
  are within its normal signal range; the initially researched ADG7421F was not
  chosen because its guaranteed near-ground range excluded them.
- Fuel excitation no longer connects the raw field lead through a resistor
  directly to HOST_3V3. It uses a reverse-blocked ground shunt, negative clamp
  and passive1N5231B backup for shunt startup. Sense and excitation paths are separate.
- Three optical dry-contact inputs, including the brake-fluid switch and two
  spares. The optical components share system ground; no galvanic-isolation claim.
- Mode/spare/brightness/replay button connections, explicit UART access, and
  GPIO26/27/28 additions checked against H4 and the manufacturer schematic.
- Oil connector return remains NC. No carrier wire is added as an engine ground.

## Findings corrected during review

| Finding | Resolution |
|---|---|
| ADC filter capacitors could remain charged as VDD fell and discharge through input clamps. | Removed CC0–CC3 completely. Filter capacitors remain on the protected switch's NO side. RC and1 MΩ discharge remain. Supply transitions still need bench observation. |
| Initial470 Ω contact-feed resistor had only about15 mV closure margin using the real LED maximum. | Changed RS to330 Ω. At25°C the1 mA proof now allows about156 Ω additional contact/wire resistance. Corrected LED upper bound to1.45 V. |
| The reference may not start quickly enough to absorb a +24 V fault while unpowered. | Added1N5231B backup Zener. At25°C its20 mA voltage specification bounds the static load line; startup peak and reference stability are still qualification items. |
| Negative fuel fault can forward-bias the feed diode toward a floating, unpowered host. | Explicitly documented this remaining test boundary; no false zero-backfeed claim. Negative host excursion, reference pin current and floating-rail tests are required before release. |
| Divider-only fault bound omitted switch input leakage. | Added adverse5 µA leakage example: approximately33 mV, leaving about0.356 V to the powered negative limit at3.6 V. This is a datasheet-test-condition calculation, not every-temperature transient proof. |
| Current firmware behavior could be confused with required behavior. | Recorded current30 ms debounce/internal pulls and required changes; spare button/inputs and per-channel PGA/diagnostics are not implemented. No firmware changed. |
| Nominal5 V at the display input was assumed to reach H4. | Explicit H4 measurement requirement. It taps an externally supplied bus; H1's reverse diode can lower that voltage. |
| Fault current division and open-circuit ADC behavior were oversimplified. | Corrected optical clamp current wording; fuel open is about25k counts, not saturation. Actual fault signatures require measurement. |
| Bench fixtures or connected senders could invalidate/damage fault tests. | Require real and dummy sensor loads disconnected, P4 absent for first fault tests, and both grounded and floating unpowered rails with diagnostic controller removed. |

## Calculation checks

`python3 scripts/check_p4_sensor_circuit.py` checks the fixed H4 map, semiconductor
pin numbers, diode direction, four ADC destinations, independent DNP bias cells,
NC oil return, absence of ADC-side capacitors, component counts, and these bounds:

- ±24 V divider output magnitude8.011 V before leakage; with the explicit
  5 µA case the negative margin is about0.356 V to the MAX4712 limit at3.6 V.
- Fuel1 kΩ bias resistor worst-case calculated dissipation about0.647 W versus
  selected2 W; optical terminal resistor about0.582 W versus2 W.
- Optical collector load atVCE0.4 V is less than0.249 mA even using3.6 V supply,
  below the stated GB saturated-CTR support at1 mA/25°C.
- Fitted80 positions,21 DNP, two conditional I²C pull-ups. BOM counts agree.

See [checks.json](checks.json) for current machine-readable results. These checks
are structural/DC arithmetic, not SPICE, Monte Carlo qualification or hardware tests.

## Remaining release gates

1. **Dynamic and off-state electrical tests:** negative floating HOST_3V3 excursion,
   MAX4712 response during brownout, fault-edge peaks at ADC and reference, reference
   stability with diode/wiring capacitance, hot leakage/cold optical closure. The
   datasheets do not give all necessary worst-case timing/temperature bounds.
2. **Defined signal limits only:** one signal-wire±24 V DC fault, intact return;
   no claim for load dump, ESD standard, simultaneous faults, or battery on ground.
   Active sensors and switches in parallel are not protected from an imposed fault.
3. **Physical assembly:** the hole map, mirrored views, adapter mapping, component
   choices and wire list are now provided and checked. Dry-fit the specified parts,
   inspect actual joints and verify the cable's engagement/indexing during construction.
   Do not substitute a package or adapter based only on pin count.
4. **Calibration and firmware:** diagnostic raw-reading mode, channel gains,
   input GPIO configuration and debounce, fuel calibration, oil sender curve and
   engine-ground offset. A body-ground oil sender remains an unresolved installed
   interface even though its sensing provision is on the board.

## Primary evidence

- [4D module and H4/FFC pinouts](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/)
- [4D schematic rev1.4](https://resources.4dsystems.com.au/datasheets/esp32p4/pdf/ESP32-P4-Schematic-REV1.4.pdf)
- [MAX4712](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX4711-MAX4713.pdf)
- [TI TLVH431A](https://www.ti.com/lit/ds/symlink/tlvh431a.pdf) and
  [ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf)
- [Toshiba TLP383](https://toshiba.semicon-storage.com/info/docget.jsp?did=28831&prodName=TLP383)
- [BAS116](https://assets.nexperia.com/documents/data-sheet/BAS116.pdf),
  [BAT54](https://assets.nexperia.com/documents/data-sheet/BAT54.pdf),
  [1N5231B](https://www.vishay.com/docs/85588/1n5221.pdf)

All findings were reviewed read-only by the independent reviewers; final file
edits and structural checks were performed by the main agent.
