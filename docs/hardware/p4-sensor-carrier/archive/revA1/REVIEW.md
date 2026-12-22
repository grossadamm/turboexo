# Rev A independent review — 2026-11-19

**Result: NOT ready to solder or connect to the vehicle.** Three independent
reviews covered power/ground, analog/digital inputs, and connector/build accuracy.
The nominal pin assignments and circuit arithmetic check out; this is not proof
of physical fit, noise immunity or fault survival. No hardware was tested.

The previous statement that the electrical review/checks "passed" was too broad:
it described nominal-operation checks, not a solder/build release. Rev A1 carries
an explicit HOLD in the README, netlist and schematic.

## Findings and disposition

| Priority | Finding | Disposition |
|---|---|---|
| High | Fuel bias R1 provides a direct path from the harness to the shared 3.3 V rail; R2 also permits internal ADC clamp injection. At 14.4 V the nominal clamp path is about 10.8 mA, above the ADS1115 10 mA absolute input-current limit. Oil and brake have related fault paths. | **Open hardware blocker.** No vehicle hookup. Design a protected front end including reverse-blocked bias paths and a fault-current destination independent of the host rail; qualify it against defined vehicle fault/transient conditions. A series resistor or a clamp to HOST_3V3 alone is insufficient. |
| High | Optional oil connector ground wire could become a parallel engine-to-display ground path. Body-ground sensor offset also corrupts low-voltage ADC readings, potentially driving them below ground. | **Ambiguous wiring fixed:** J3/2 is now NC in all artifacts, no added engine ground wire. **Interface validation remains open:** J3 unplugged/R3 empty; characterize ground offset and sender, then decide whether a protected differential/reference-aware interface or isolated two-terminal sender is needed. |
| High | No verified mating-side/solder-side pin map, keying, dimensions, socket engagement or perfboard placement. H4's live 5 V pins remain present even though the carrier leaves them NC. Reversed/offset insertion can short power. | **Open assembly blocker.** Obtain actual module/socket/perfboard dimensions and reference views; produce front/back layout and point-to-point continuity schedule, with indexed mounting that prevents reversal/offset. |
| Medium | Full H4 socket covers the ECU UART and dash-button pins. Rev A had no explicit route onward. | **Electrical access fixed:** J6 added for TX17, RX18, Mode19, Brightness20, Replay21, GND. Physical placement still pending. J6 is 3.3 V logic only, not a level translator. ECU connection remains blocked pending voltage and power-off behavior verification. |
| Medium | Test instructions assumed the default dashboard could report uncalibrated raw ADC counts. It skips bus setup with empty profiles. | **Procedure corrected.** A diagnostic firmware/tool is required before raw-data acceptance and calibration. It has not been implemented or flashed here. |
| Medium | Generic ADS1115 breakout pulls, actual chip supply and pin order/pitch are not physically verified. | **Open measurement blocker.** Verify labels and supply net; measure pull-ups and add R7/R8 only if needed. Sender excitation must equal the actual ADC supply. |
| Medium | Oil bias/curve unknown; fuel float resistance is not a tank-volume curve. Brake contact wetting/current behavior has not been tested at the new low current. | **Open calibration/functional checks.** Keep oil disconnected. Validate fuel using measured quantities; validate reservoir contact switching at the circuit's approximately 0.3 mA. |

## Verified nominal behavior

- Official 4D documentation agrees with H4/3–4 ground, H4/25 GPIO15,
  H4/26 GPIO16, H4/28 GPIO14, user FFC/20 3.3 V and FFC/21 ground.
  Manufacturer rev1.4 schematic shows the chosen GPIO bank and FFC supply on
  ESP-3V3. ESP-EN reset does not require disconnecting this shared rail.
- ADS1115 address 0x48, A0 fuel/A1 oil, ±4.096 V range and 128 SPS match the
  current firmware source. This gain's range does not extend the analog voltage
  limit beyond its supply. Firmware I²C speed is 100 kHz.
- Fuel at nominal 3.3 V / 1 kΩ bias: 7 Ω → 22.94 mV / 184 counts;
  110 Ω → 327.03 mV / 2616 counts. Input RC time constant is about 101–110 µs
  over that range (200 µs open). Sender dissipation with 1 kΩ bias peaks at
  2.72 mW, but that does not establish an unknown sender's heating tolerance.
- Brake closed: 0.300 V nominal; with 1% resistor tolerances its maximum is
  approximately 0.3055 V at 3.3 V, below the 4D specified 0.825 V low threshold.
  Open: 3.3 V. An open wire is indistinguishable from a normal open switch.
- With a grounded sender, a +10 mV ground offset can appear as roughly +3 Ω
  near the low end. Existing ground straps alone do not establish adequate
  measurement accuracy. Fuel return isolation must be checked too; do not
  create a second chassis bond through a purported dedicated sender return.

## Required before solder release

1. Complete and independently review the vehicle-input protection and grounding
   design. No direct battery-fault tests on the current board/P4.
2. Identify the actual host PCB revision, socket geometry and exposed post length,
   carrier envelope, supports and connector orientations. Select exact sensor
   connectors/mates, wire sizes and ADC socket after dimensions are known.
3. Produce the actual placement and both viewing directions. In particular,
   ensure female socket body does not obstruct the wire-termination side.
4. Validate the assembled FFC cable/breakout pin mapping unpowered; establish
   HOST_3V3 and GND continuity, then measure voltages with ADC and senders removed.
5. Supply the raw-ADC diagnostic and complete resistor/switch bench tests.
   Vehicle acceptance follows protection verification, not the other way round.

## Evidence

- [4D pinouts and electrical specifications](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/)
- [4D rev1.4 schematic](https://resources.4dsystems.com.au/datasheets/esp32p4/pdf/ESP32-P4-Schematic-REV1.4.pdf)
- [Passive gen4-Breakout and FFC orientation](https://resources.4dsystems.com.au/datasheets/accessories/gen4-Breakout/)
- [TI ADS1115 datasheet](https://www.ti.com/lit/ds/symlink/ads1115.pdf), §§5.1, 5.3, 7.3.1, 9.1.3
- [Mazda workshop manual](https://www.mellens.net/mazda/Mazda-Miata-1999-2001.pdf):
  fuel inspection points at printed 09-22-7; brake-switch polarity at 04-11-8;
  OEM fuel-sender PCM path requires actual-harness isolation verification.
- [Samtec SSW mechanical drawing](https://suddendocs.samtec.com/catalog_english/ssw_th.pdf):
  0.635 mm square mating posts, 3.68–6.35 mm insertion depth; verify on the host.
- Current firmware read-only: `firmware/cluster/main/ads1115.cpp` in
  `/Users/adamgross/dev/t3-worktrees/TurboExo/t3-22b12dda-b93f1301a89e0543`:
  empty calibration skips bus initialization; `sample_channel` also skips absent
  profiles. `main/platform.hpp` confirms GPIO assignments.

Rev A1 updates were checked locally for net consistency and regenerated artifacts.
This review is not a certification or a substitute for the outstanding measurements.
