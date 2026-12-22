# Rev D — lightweight protection soldering guide

**REVIEW HOLD:** the latest ground audit found a fault path through connected sensors and their direct returns that bypasses the divider. Do not treat this layout as ready for the installed harness; resolve return wiring before ordering the final build.

Use isolated-pad perfboard with at least 30 columns × 22 rows on a 2.54 mm grid. The usable hole grid spans 73.66 × 53.34 mm; allow board-edge margin. An 80 × 60 mm blank fits only if it actually has this many holes; a 90 × 70 mm blank is easier to source.
Mark C1R1 at upper-left on the component face. It is upper-right on the mirrored solder face. All parts face up; insulated lap-soldered jumpers run below.

P1 connects to the gen4 breakout with SIX wires: 3V3→pad20, GND→21, SDA→6, SCL→7, MODE→10, SPARE→13. P1.NC has NO WIRE. Brake now enters ADS1115 A2; do not connect it to GPIO14/pad5. U1 is a labelled connection row for a short harness to the existing separately supported ADC module.

Fit R1–R7, R11–R14, C1–C4 and D1/D2. R8 and D3 stay empty. R9/R10 fit only if needed. The three 100k/1.50k dividers and the 330Ω bleed MUST be 1% metal film, temperature coefficient ≤100ppm/°C, rated −40..+125°C or wider; all resistors ≥¼ W. Other 1k/10k parts may be 5% and reused. Axial body ≤6.5 ×3 mm, 10.16 mm lead spacing; capacitors 100nF ≥10V, 5.08mm spacing. Use Vishay 1N4148-TAP for the stated leakage budget. The black band goes to its K hole.

## Placement

| Part | Value | Hole assignments |
|---|---|---|
| P1 | wires to gen4-Breakout | 3V3=C22R2 (3V3); GND=C23R2 (GND); SDA=C24R2 (SDA); SCL=C25R2 (SCL); NC=C26R2 (NC); MODE=C27R2 (MODE); SPARE=C28R2 (SPARE) |
| U1 | short wires to existing ADS1115 labels | VDD=C3R2 (3V3); GND=C4R2 (GND); SCL=C5R2 (SCL); SDA=C6R2 (SDA); ADDR=C7R2 (GND); ALRT=C8R2 (NC); A0=C9R2 (ADC0); A1=C10R2 (ADC1); A2=C11R2 (ADC2); A3=C12R2 (NC) |
| J2 | FUEL | 1=C3R21 (FUEL); 2=C4R21 (GND) |
| J3 | OIL (leave unplugged) | 1=C10R21 (OIL); 2=C11R21 (NC) |
| J4 | BRAKE FLUID | 1=C17R21 (BRAKE_SW); 2=C18R21 (GND) |
| J11 | MODE BUTTON | 1=C23R21 (MODE_SW); 2=C24R21 (GND) |
| J12 | SPARE BUTTON | 1=C27R21 (SPARE_SW); 2=C28R21 (GND) |
| D1 | 1N4148-TAP Vishay axial | A=C3R10 (3V3); K=C7R10 (FUEL_BIAS) |
| D2 | 1N4148-TAP Vishay axial | A=C17R10 (3V3); K=C21R10 (BRAKE_BIAS) |
| D3 | 1N4148-TAP Vishay axial | A=C10R10 (3V3); K=C14R10 (OIL_BIAS) |
| R1 | 1k ≥0.25W | 1=C3R12 (FUEL_BIAS); 2=C7R12 (FUEL) |
| R2 | 100k 1% metal-film | 1=C3R15 (FUEL); 2=C7R15 (ADC0) |
| R3 | 100k 1% metal-film | 1=C10R15 (OIL); 2=C14R15 (ADC1) |
| R4 | 100k 1% metal-film | 1=C17R15 (BRAKE_SW); 2=C21R15 (ADC2) |
| R5 | 1k ≥0.25W | 1=C23R16 (MODE); 2=C27R16 (MODE_SW) |
| R6 | 1k ≥0.25W | 1=C23R18 (SPARE); 2=C27R18 (SPARE_SW) |
| R7 | 10k ≥0.25W | 1=C17R12 (BRAKE_BIAS); 2=C21R12 (BRAKE_SW) |
| R8 | oil bias TBD — EMPTY | 1=C10R12 (OIL_BIAS); 2=C14R12 (OIL) |
| R9 | 4.7k only if needed | 1=C3R8 (3V3); 2=C7R8 (SDA) |
| R10 | 4.7k only if needed | 1=C10R8 (3V3); 2=C14R8 (SCL) |
| R11 | 1.50k 1% metal-film | 1=C3R17 (ADC0); 2=C7R17 (GND) |
| C2 | 100nF ≥10V | 1=C3R19 (ADC0); 2=C5R19 (GND) |
| R12 | 1.50k 1% metal-film | 1=C10R17 (ADC1); 2=C14R17 (GND) |
| C3 | 100nF ≥10V | 1=C10R19 (ADC1); 2=C12R19 (GND) |
| R13 | 1.50k 1% metal-film | 1=C17R17 (ADC2); 2=C21R17 (GND) |
| C4 | 100nF ≥10V | 1=C17R19 (ADC2); 2=C19R19 (GND) |
| R14 | 330R 1% metal-film | 1=C23R8 (3V3); 2=C27R8 (GND) |
| C1 | 100nF ≥10V | 1=C3R4 (3V3); 2=C5R4 (GND) |

## Underside wiring

G1–G15 form one continuous ground wire from C3 to C17 on R6. V1–V9 form one continuous 3.3V wire from C20 to C28 on R6. Leave the gap empty. Every other wire is insulated; crossings are NOT joints. The conditional wires touching R8/D3 stay absent. Internal two-conductor checks exclude external pigtail terminations; prepare both wire ends before soldering a shared pad.

| Wire | Net | From | To | Condition |
|---|---|---|---|---|
| W001 | GND | G1 [3, 6] | G2 [4, 6] | G continuous bus |
| W002 | GND | G2 [4, 6] | G3 [5, 6] | G continuous bus |
| W003 | GND | G3 [5, 6] | G4 [6, 6] | G continuous bus |
| W004 | GND | G4 [6, 6] | G5 [7, 6] | G continuous bus |
| W005 | GND | G5 [7, 6] | G6 [8, 6] | G continuous bus |
| W006 | GND | G6 [8, 6] | G7 [9, 6] | G continuous bus |
| W007 | GND | G7 [9, 6] | G8 [10, 6] | G continuous bus |
| W008 | GND | G8 [10, 6] | G9 [11, 6] | G continuous bus |
| W009 | GND | G9 [11, 6] | G10 [12, 6] | G continuous bus |
| W010 | GND | G10 [12, 6] | G11 [13, 6] | G continuous bus |
| W011 | GND | G11 [13, 6] | G12 [14, 6] | G continuous bus |
| W012 | GND | G12 [14, 6] | G13 [15, 6] | G continuous bus |
| W013 | GND | G13 [15, 6] | G14 [16, 6] | G continuous bus |
| W014 | GND | G14 [16, 6] | G15 [17, 6] | G continuous bus |
| W015 | GND | G1 [3, 6] | P1.GND [23, 2] | fit |
| W016 | GND | G2 [4, 6] | U1.GND [4, 2] | fit |
| W017 | GND | G3 [5, 6] | U1.ADDR [7, 2] | fit |
| W018 | GND | G4 [6, 6] | C1.2 [5, 4] | fit |
| W019 | GND | G5 [7, 6] | C2.2 [5, 19] | fit |
| W020 | GND | G6 [8, 6] | C3.2 [12, 19] | fit |
| W021 | GND | G7 [9, 6] | C4.2 [19, 19] | fit |
| W022 | GND | G8 [10, 6] | R11.2 [7, 17] | fit |
| W023 | GND | G9 [11, 6] | R12.2 [14, 17] | fit |
| W024 | GND | G10 [12, 6] | R13.2 [21, 17] | fit |
| W025 | GND | G11 [13, 6] | J2.2 [4, 21] | fit |
| W026 | GND | G12 [14, 6] | J4.2 [18, 21] | fit |
| W027 | GND | G13 [15, 6] | J11.2 [24, 21] | fit |
| W028 | GND | G14 [16, 6] | J12.2 [28, 21] | fit |
| W029 | GND | G15 [17, 6] | R14.2 [27, 8] | fit |
| W030 | 3V3 | V1 [20, 6] | V2 [21, 6] | V continuous bus |
| W031 | 3V3 | V2 [21, 6] | V3 [22, 6] | V continuous bus |
| W032 | 3V3 | V3 [22, 6] | V4 [23, 6] | V continuous bus |
| W033 | 3V3 | V4 [23, 6] | V5 [24, 6] | V continuous bus |
| W034 | 3V3 | V5 [24, 6] | V6 [25, 6] | V continuous bus |
| W035 | 3V3 | V6 [25, 6] | V7 [26, 6] | V continuous bus |
| W036 | 3V3 | V7 [26, 6] | V8 [27, 6] | V continuous bus |
| W037 | 3V3 | V8 [27, 6] | V9 [28, 6] | V continuous bus |
| W038 | 3V3 | V1 [20, 6] | P1.3V3 [22, 2] | fit |
| W039 | 3V3 | V2 [21, 6] | U1.VDD [3, 2] | fit |
| W040 | 3V3 | V3 [22, 6] | C1.1 [3, 4] | fit |
| W041 | 3V3 | V4 [23, 6] | R14.1 [23, 8] | fit |
| W042 | 3V3 | V5 [24, 6] | D1.A [3, 10] | fit |
| W043 | 3V3 | V6 [25, 6] | D2.A [17, 10] | fit |
| W044 | 3V3 | V7 [26, 6] | D3.A [10, 10] | D3 |
| W045 | 3V3 | V8 [27, 6] | R9.1 [3, 8] | R9 |
| W046 | 3V3 | V9 [28, 6] | R10.1 [10, 8] | R10 |
| W047 | SDA | P1.SDA [24, 2] | U1.SDA [6, 2] | fit |
| W048 | SDA | U1.SDA [6, 2] | R9.2 [7, 8] | R9 |
| W049 | SCL | P1.SCL [25, 2] | U1.SCL [5, 2] | fit |
| W050 | SCL | U1.SCL [5, 2] | R10.2 [14, 8] | R10 |
| W051 | MODE | P1.MODE [27, 2] | R5.1 [23, 16] | fit |
| W052 | SPARE | P1.SPARE [28, 2] | R6.1 [23, 18] | fit |
| W053 | ADC0 | U1.A0 [9, 2] | R2.2 [7, 15] | fit |
| W054 | ADC0 | R2.2 [7, 15] | R11.1 [3, 17] | fit |
| W055 | ADC0 | R11.1 [3, 17] | C2.1 [3, 19] | fit |
| W056 | ADC1 | U1.A1 [10, 2] | R3.2 [14, 15] | fit |
| W057 | ADC1 | R3.2 [14, 15] | R12.1 [10, 17] | fit |
| W058 | ADC1 | R12.1 [10, 17] | C3.1 [10, 19] | fit |
| W059 | ADC2 | U1.A2 [11, 2] | R4.2 [21, 15] | fit |
| W060 | ADC2 | R4.2 [21, 15] | R13.1 [17, 17] | fit |
| W061 | ADC2 | R13.1 [17, 17] | C4.1 [17, 19] | fit |
| W062 | FUEL | J2.1 [3, 21] | R1.2 [7, 12] | fit |
| W063 | FUEL | R1.2 [7, 12] | R2.1 [3, 15] | fit |
| W064 | OIL | J3.1 [10, 21] | R3.1 [10, 15] | fit |
| W065 | OIL | R3.1 [10, 15] | R8.2 [14, 12] | R8 |
| W066 | BRAKE_SW | J4.1 [17, 21] | R4.1 [17, 15] | fit |
| W067 | BRAKE_SW | R4.1 [17, 15] | R7.2 [21, 12] | fit |
| W068 | MODE_SW | J11.1 [23, 21] | R5.2 [27, 16] | fit |
| W069 | SPARE_SW | J12.1 [27, 21] | R6.2 [27, 18] | fit |
| W070 | FUEL_BIAS | D1.K [7, 10] | R1.1 [3, 12] | fit |
| W071 | BRAKE_BIAS | D2.K [21, 10] | R7.1 [17, 12] | fit |
| W072 | OIL_BIAS | D3.K [14, 10] | R8.1 [10, 12] | R8 |

## Bench checks

Check continuity and polarity before power, especially the diode bands, divider bottoms and R14 bleed. Use 3.3V current-limited bench power with BOTH display and vehicle disconnected first. Confirm the ADC module local supply bypass and pull-ups. See [the electrical guide](../README.md) for staged normal-input and positive-fault validation, firmware gain changes, and the explicit exclusion of negative faults. Never connect actual sensors/switches during fault tests.
