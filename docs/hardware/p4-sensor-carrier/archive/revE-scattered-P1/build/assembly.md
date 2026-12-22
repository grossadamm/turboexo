# Rev E — optimized perfboard solder guide (D2 circuit)

**4 insulated jumpers, 3 bare rail pieces and 23 adjacent joins** for the base build. The six display leads are harness wires; the ADC plugs directly into U1.

[Component face](component-view.svg) · [Non-mirrored wiring](wiring-component-orientation.svg) · [Mirrored solder face](solder-wiring.svg) · [Layout checks](checks.json)

Use isolated-pad perfboard with 30 × 22 usable holes at 2.54 mm pitch, pads up to 2.2 mm across, and holes that fit the selected leads. The hole centers span 73.66 × 53.34 mm. Center the grid on an 80 × 60 mm or larger blank. Mark C1R1 at top left on the component face and top right on the solder face. Both drawings and all tables use the same hole names.

1. Dry-fit the parts on the component face. Use 10.16 mm lead spacing for axial parts and 5.08 mm for the capacitors. Use straight 2.54 mm two-pin headers with a carrier-side body up to 5.08 × 3.3 mm. P1 is six dispersed pigtail pads. Put any harness disconnect off the carrier. U1 is a straight 1×10 FEMALE socket, 2.54 mm pitch, body at most 25.9 × 3.0 mm, at C26R2–C26R11. The user reports the female ADC headers already soldered: preserve them. VDD is row 2 and A3 row 11 in this coordinate map. Actual module/body clearance is not verified by these drawings; nearby display pigtails need clearance checking. ALRT/A3 socket contacts remain electrically isolated. Use wire up to 1.25 mm outside diameter at P1 and dress it away from the component bodies. Keep the SCL and SDA pigtails to the left of R9. Hold the fitted parts and pigtails in place before soldering the rails and joins. Keep the named tails untrimmed until you form the joins.
2. Fit and bend V, G1 and G2 from single pieces of 0.5–0.65 mm tinned copper wire. Lay them against the underside pad centers. Solder to the listed taps and anchor pads. G1 and G2 meet at C22R7. Leave the other holes along the rail reserved for that net.
3. Make the B joins on the underside. Bend the listed lead tail onto the adjacent pad and solder there. If a tail has been clipped, or the table says scrap, lap-solder a short piece of clipped new component lead at both pads. Keep one through-lead per hole. The three ADC join pads take two tails and one jumper end on the copper face. With pull-ups fitted, the P1 SDA and SCL pads also take three-way lap joints including the respective pigtail. Tin the ends and lay them flat in their shown directions.
4. Lap-solder W1–W4 on the underside, with W4 over W3 at their crossing. Strip no more than 1.2 mm at each end and center the entire stripped section on its assigned pad; do not let bare strands project along the route toward adjacent copper. Keep insulation intact at every crossing. Leave the crossing holes C22R9, C22R14 and C22R19 free of solder blobs. Secure the insulated wires clear of bare joints and add strain relief to the harnesses.
5. Leave D3 and R8 empty, and leave J3 unplugged. Fit R9 or R10 only if the measured I²C bus needs the corresponding pull-up. R9 adds B26 and R10 adds W5. Keep J2/2, J3/2, P1.NC, U1.ALRT and U1.A3 isolated.

Use the resistor ratings and diode type in [PARTS.md](../PARTS.md). The diode bands face the K holes on the right.

## Parts and connector holes

| Part | Value or label | Holes |
| --- | --- | --- |
| P1 | 3V3 OUTPUT pad plus H4 wires | 3V3 C27R2 · GND C20R6 · SDA C27R5 · SCL C27R4 · NC C28R14 · MODE C28R13 · SPARE C28R18 |
| U1 | ADS1115 direct plug-in 1x10 female socket | VDD C26R2 · GND C26R3 · SCL C26R4 · SDA C26R5 · ADDR C26R6 · ALRT C26R7 · A0 C26R8 · A1 C26R9 · A2 C26R10 · A3 C26R11 |
| J2 | FUEL / pin2 NC | 1 C12R7 · 2 C13R7 |
| J3 | OIL (leave unplugged) | 1 C13R12 · 2 C12R12 |
| J4 | BRAKE FLUID | 1 C12R17 · 2 C13R17 |
| J11 | MODE BUTTON | 1 C23R12 · 2 C22R12 |
| J12 | SPARE BUTTON | 1 C23R17 · 2 C22R17 |
| D1 | 1N4148-TAP Vishay axial | A C3R8 · K C7R8 |
| D2 | 1N4148-TAP Vishay axial | A C3R18 · K C7R18 |
| D3 | 1N4148-TAP Vishay axial | A C3R13 · K C7R13 |
| R1 | 1k ≥0.25W | 1 C8R8 · 2 C12R8 |
| R2 | 100k 1% metal-film | 1 C13R8 · 2 C17R8 |
| R3 | 100k 1% metal-film | 1 C13R13 · 2 C17R13 |
| R4 | 100k 1% metal-film | 1 C13R18 · 2 C17R18 |
| R5 | 1k ≥0.25W | 1 C27R13 · 2 C23R13 |
| R6 | 1k ≥0.25W | 1 C27R18 · 2 C23R18 |
| R7 | 10k ≥0.25W | 1 C8R18 · 2 C12R18 |
| R8 | oil bias TBD — EMPTY | 1 C8R13 · 2 C12R13 |
| R9 | 4.7k only if needed | 1 C28R2 · 2 C28R6 |
| R10 | 4.7k only if needed | 1 C30R2 · 2 C30R6 |
| R11 | 1.50k 1% metal-film | 1 C18R8 · 2 C22R8 |
| C2 | 100nF ≥10V | 1 C20R10 · 2 C22R10 |
| R12 | 1.50k 1% metal-film | 1 C18R13 · 2 C22R13 |
| C3 | 100nF ≥10V | 1 C20R15 · 2 C22R15 |
| R13 | 1.50k 1% metal-film | 1 C18R18 · 2 C22R18 |
| C4 | 100nF ≥10V | 1 C20R20 · 2 C22R20 |
| R14 | 330R 1% metal-film | 1 C18R2 · 2 C18R6 |
| R15 | 2.20k 1% metal-film | 1 C26R22 · 2 C22R22 |
| C1 | 100nF ≥10V | 1 C24R2 · 2 C24R4 |

## Bare rails

Cut each rail as one piece. The path lists the bends. The tap list gives every soldered hole. Add a few millimeters to the stated path length for forming and trim.

| Rail | Path | Length | Solder points |
| --- | --- | ---: | --- |
| V 3V3 | C3R18 → C3R2 → C30R2 | 109.2 mm | C3R18 D2.A · C3R14 V_LEG · C3R13 D3.A (reserved) · C3R8 D1.A · C3R2 V_CORNER · C10R2 V_TOP · C18R2 R14.1 · C24R2 C1.1 · C26R2 U1.VDD · C27R2 P1.3V3 · C28R2 R9.1 (if fitted) · C29R2 V_TIP · C30R2 R10.1 (if fitted) |
| G1 GND | C22R7 → C22R22 | 38.1 mm | C22R7 GND_T · C22R8 R11.2 · C22R10 C2.2 · C22R12 J11.2 · C22R13 R12.2 · C22R15 C3.2 · C22R17 J12.2 · C22R18 R13.2 · C22R20 C4.2 · C22R22 R15.2 |
| G2 GND | C18R6 → C20R6 → C20R7 → C25R7 → C25R6 → C24R6 → C24R3 → C26R3 | 38.1 mm | C18R6 R14.2 · C20R6 P1.GND · C22R7 GND_T · C25R6 ADDR_JOIN · C24R4 C1.2 · C26R3 U1.GND |

## Short underside joins

| Join | From | To | Tail or scrap |
| --- | --- | --- | --- |
| B01 | C7R8 D1.K | C8R8 R1.1 | D1.K |
| B02 | C12R8 R1.2 | C13R8 R2.1 | R2.1 |
| B03 | C12R7 J2.1 | C12R8 R1.2 | R1.2 |
| B04 | C17R8 R2.2 | C18R8 R11.1 | R2.2 |
| B05 | C18R8 R11.1 | C19R9 ADC0_JOIN | R11.1 |
| B06 | C20R10 C2.1 | C19R9 ADC0_JOIN | C2.1 |
| B07 (reserved) | C7R13 D3.K | C8R13 R8.1 | D3.K |
| B08 (reserved) | C12R13 R8.2 | C13R13 R3.1 | R8.2 |
| B09 | C13R12 J3.1 | C13R13 R3.1 | R3.1 |
| B10 | C17R13 R3.2 | C18R13 R12.1 | R3.2 |
| B11 | C18R13 R12.1 | C19R14 ADC1_JOIN | R12.1 |
| B12 | C20R15 C3.1 | C19R14 ADC1_JOIN | C3.1 |
| B13 | C7R18 D2.K | C8R18 R7.1 | D2.K |
| B14 | C12R18 R7.2 | C13R18 R4.1 | R4.1 |
| B15 | C12R17 J4.1 | C12R18 R7.2 | R7.2 |
| B16 | C17R18 R4.2 | C18R18 R13.1 | R4.2 |
| B17 | C18R18 R13.1 | C19R19 ADC2_JOIN | R13.1 |
| B18 | C20R20 C4.1 | C19R19 ADC2_JOIN | C4.1 |
| B19 | C23R12 J11.1 | C23R13 R5.2 | R5.2 |
| B20 | C27R13 R5.1 | C28R13 P1.MODE | R5.1 |
| B21 | C23R17 J12.1 | C23R18 R6.2 | R6.2 |
| B22 | C27R18 R6.1 | C28R18 P1.SPARE | R6.1 |
| B23 | C26R6 U1.ADDR | C25R6 ADDR_JOIN | Scrap |
| B24 | C26R5 U1.SDA | C27R5 P1.SDA | Scrap |
| B25 | C26R4 U1.SCL | C27R4 P1.SCL | Scrap |
| B26 (optional)  | C28R6 R9.2 | C27R5 P1.SDA | R9.2 |

## Insulated jumpers

Install in number order. Fractional coordinates locate bends between holes. Solder only at each jumper’s two ends.

| Wire | Net | From | Path between ends | To |
| --- | --- | --- | --- | --- |
| W1 | ADC0 | C19R9 ADC0_JOIN | C22R9 → (23.4, 8) | C26R8 U1.A0 |
| W2 | ADC1 | C19R14 ADC1_JOIN | (23.9, 14) → (23.9, 9.85) → (25.15, 9) | C26R9 U1.A1 |
| W3 | ADC2 | C19R19 ADC2_JOIN | (24.65, 19) → (24.65, 10.55) | C26R10 U1.A2 |
| W4 | BRAKE_RETURN | C13R17 J4.2 | (14, 16.1) → (23.5, 16.1) → (25.5, 18.5) | C26R22 R15.1 |
| W5 (optional) | SCL | C27R4 P1.SCL | (29.2, 4.35) → (29.35, 5.2) | C30R6 R10.2 |

## External pigtails

| P1 pad | Carrier hole | Display end |
| --- | --- | --- |
| 3V3 | C27R2 | labelled 3V3 OUTPUT solder pad |
| GND | C20R6 | H4 pin 3, GND |
| SDA | C27R5 | H4 pin 25, GPIO15 |
| SCL | C27R4 | H4 pin 26, GPIO16 |
| NC | C28R14 | unconnected |
| MODE | C28R13 | H4 pin 21, GPIO19 |
| SPARE | C28R18 | H4 pin 20, GPIO26 |

Connect U1 pad labels to the matching ADS1115 labels. Connect brake through A2. H4 pins 1 and 2 are 5 V and stay unused. Keep the six display connections disconnectable for bench testing.

Check continuity along each rail, isolation of all five NC pads, diode polarity, and about 2.2 kΩ from J4/2 to P1.GND with the harness detached. Follow the existing [power and protection checks](../README.md) and [shared-ground wiring](../GROUNDING.md) before vehicle connection.
