# Rev C — simple carrier soldering guide

Use isolated-pad perfboard with at least 24 columns × 18 rows on a 2.54 mm grid (about 65 × 49 mm minimum; a 70 × 50 mm blank is convenient).
Mark C1R1 at the upper-left of the component face. On the mirrored solder face that same hole is upper-right. All parts face up; lap-solder insulated wires underneath.

P1 and U1 are labelled solder-pad rows; headers are optional. P1 takes seven wires from the gen4 breakout. U1 takes short wires (preferably ≤50 mm) to the existing ADC module, separately supported. Reuse its socket on the module end if desired. No module-body dimensions or orientation are assumed. Confirm the ADC already has its local VDD bypass capacitor; C1 is the carrier bypass.

Fit only R1–R7 and C1–C3 initially. R8 stays empty. Add R9/R10 only if measured I²C pull-ups require them. Keep the oil sender unplugged. Reuse the old two-pin headers for J2/J3/J4/J11/J12 if undamaged. Resistors may be 5% and ≥¼ W, body ≤6.5 × 3 mm; bend to 10.16 mm spacing. Capacitors are 100 nF nonpolar ceramic ≥10 V, body ≤6 × 4 mm, 5.08 mm lead spacing.

## Placement

| Part | Value | Hole assignments |
|---|---|---|
| P1 | wires to gen4-Breakout | 3V3=C15R2 (3V3); GND=C16R2 (GND); SDA=C17R2 (SDA); SCL=C18R2 (SCL); BRAKE=C19R2 (BRAKE); MODE=C20R2 (MODE); SPARE=C21R2 (SPARE) |
| U1 | short wires to existing ADS1115 labels | VDD=C3R2 (3V3); GND=C4R2 (GND); SCL=C5R2 (SCL); SDA=C6R2 (SDA); ADDR=C7R2 (GND); ALRT=C8R2 (NC); A0=C9R2 (ADC0); A1=C10R2 (ADC1); A2=C11R2 (NC); A3=C12R2 (NC) |
| J2 | FUEL | 1=C3R17 (FUEL); 2=C4R17 (GND) |
| J3 | OIL (leave unplugged) | 1=C8R17 (OIL); 2=C9R17 (NC) |
| J4 | BRAKE FLUID | 1=C13R17 (BRAKE_SW); 2=C14R17 (GND) |
| J11 | MODE BUTTON | 1=C18R17 (MODE_SW); 2=C19R17 (GND) |
| J12 | SPARE BUTTON | 1=C22R17 (SPARE_SW); 2=C23R17 (GND) |
| R1 | 1k ≥0.25W | 1=C3R10 (3V3); 2=C7R10 (FUEL) |
| R2 | 1k ≥0.25W | 1=C3R13 (FUEL); 2=C7R13 (ADC0) |
| R3 | 1k ≥0.25W | 1=C9R13 (OIL); 2=C13R13 (ADC1) |
| R4 | 1k ≥0.25W | 1=C16R12 (BRAKE); 2=C20R12 (BRAKE_SW) |
| R5 | 1k ≥0.25W | 1=C16R14 (MODE); 2=C20R14 (MODE_SW) |
| R6 | 1k ≥0.25W | 1=C16R8 (SPARE); 2=C20R8 (SPARE_SW) |
| R7 | 10k ≥0.25W | 1=C16R10 (3V3); 2=C20R10 (BRAKE) |
| R8 | oil bias TBD — EMPTY | 1=C9R10 (3V3); 2=C13R10 (OIL) |
| R9 | 4.7k only if needed | 1=C3R8 (3V3); 2=C7R8 (SDA) |
| R10 | 4.7k only if needed | 1=C9R8 (3V3); 2=C13R8 (SCL) |
| C1 | 100nF ≥10V | 1=C3R4 (3V3); 2=C5R4 (GND) |
| C2 | 100nF ≥10V | 1=C3R15 (FUEL); 2=C5R15 (GND) |
| C3 | 100nF ≥10V | 1=C9R15 (OIL); 2=C11R15 (GND) |

## Underside wiring

Make G1–G10 one continuous ground wire across C3–C12 on R6; V1–V8 one continuous 3.3 V wire across C16–C23 on R6. Leave the gap between the two bars empty. Solder at each named tap. Use insulated wires for every other connection; crossings are not joints. Cover the checked bars with insulating tape.

The two optional pull-up resistors each add two wires. All wires touching R8 remain absent. Keep bare ends short; prepare all ends that share a pad before heating it. The two-conductor check counts internal wires only. External P1/U1 pigtails add their own terminations: place those leads from the component face or use headers, with internal lap joints below. Do not force multiple leads through one hole.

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
| W010 | GND | G1 [3, 6] | P1.GND [16, 2] | fit |
| W011 | GND | G2 [4, 6] | U1.GND [4, 2] | fit |
| W012 | GND | G3 [5, 6] | U1.ADDR [7, 2] | fit |
| W013 | GND | G4 [6, 6] | C1.2 [5, 4] | fit |
| W014 | GND | G5 [7, 6] | C2.2 [5, 15] | fit |
| W015 | GND | G6 [8, 6] | C3.2 [11, 15] | fit |
| W016 | GND | G7 [9, 6] | J2.2 [4, 17] | fit |
| W017 | GND | G8 [10, 6] | J4.2 [14, 17] | fit |
| W018 | GND | G9 [11, 6] | J11.2 [19, 17] | fit |
| W019 | GND | G10 [12, 6] | J12.2 [23, 17] | fit |
| W020 | 3V3 | V1 [16, 6] | V2 [17, 6] | V continuous bus |
| W021 | 3V3 | V2 [17, 6] | V3 [18, 6] | V continuous bus |
| W022 | 3V3 | V3 [18, 6] | V4 [19, 6] | V continuous bus |
| W023 | 3V3 | V4 [19, 6] | V5 [20, 6] | V continuous bus |
| W024 | 3V3 | V5 [20, 6] | V6 [21, 6] | V continuous bus |
| W025 | 3V3 | V6 [21, 6] | V7 [22, 6] | V continuous bus |
| W026 | 3V3 | V7 [22, 6] | V8 [23, 6] | V continuous bus |
| W027 | 3V3 | V1 [16, 6] | P1.3V3 [15, 2] | fit |
| W028 | 3V3 | V2 [17, 6] | U1.VDD [3, 2] | fit |
| W029 | 3V3 | V3 [18, 6] | C1.1 [3, 4] | fit |
| W030 | 3V3 | V4 [19, 6] | R1.1 [3, 10] | fit |
| W031 | 3V3 | V5 [20, 6] | R7.1 [16, 10] | fit |
| W032 | 3V3 | V6 [21, 6] | R8.1 [9, 10] | R8 |
| W033 | 3V3 | V7 [22, 6] | R9.1 [3, 8] | R9 |
| W034 | 3V3 | V8 [23, 6] | R10.1 [9, 8] | R10 |
| W035 | SDA | P1.SDA [17, 2] | U1.SDA [6, 2] | fit |
| W036 | SDA | U1.SDA [6, 2] | R9.2 [7, 8] | R9 |
| W037 | SCL | P1.SCL [18, 2] | U1.SCL [5, 2] | fit |
| W038 | SCL | U1.SCL [5, 2] | R10.2 [13, 8] | R10 |
| W039 | BRAKE | P1.BRAKE [19, 2] | R4.1 [16, 12] | fit |
| W040 | BRAKE | R4.1 [16, 12] | R7.2 [20, 10] | fit |
| W041 | MODE | P1.MODE [20, 2] | R5.1 [16, 14] | fit |
| W042 | SPARE | P1.SPARE [21, 2] | R6.1 [16, 8] | fit |
| W043 | ADC0 | U1.A0 [9, 2] | R2.2 [7, 13] | fit |
| W044 | ADC1 | U1.A1 [10, 2] | R3.2 [13, 13] | fit |
| W045 | FUEL | J2.1 [3, 17] | R1.2 [7, 10] | fit |
| W046 | FUEL | R1.2 [7, 10] | R2.1 [3, 13] | fit |
| W047 | FUEL | R2.1 [3, 13] | C2.1 [3, 15] | fit |
| W048 | OIL | J3.1 [8, 17] | R3.1 [9, 13] | fit |
| W049 | OIL | R3.1 [9, 13] | C3.1 [9, 15] | fit |
| W050 | OIL | C3.1 [9, 15] | R8.2 [13, 10] | R8 |
| W051 | BRAKE_SW | J4.1 [13, 17] | R4.2 [20, 12] | fit |
| W052 | MODE_SW | J11.1 [18, 17] | R5.2 [20, 14] | fit |
| W053 | SPARE_SW | J12.1 [22, 17] | R6.2 [20, 8] | fit |

## Before power

Check each net against the wire list, and check that the ground and 3.3 V bars are not shorted. Check U1 labels rather than a guessed module pin orientation. Verify gen4 pad20 really supplies 3.3 V before connecting it. No 5 V or raw vehicle-voltage lead connects to this board. Use a current-limited 3.3 V bench supply first with the display/vehicle disconnected. Confirm the old fuel/PCM/gauge excitation is isolated and the brake input is a dry contact before vehicle wiring.
