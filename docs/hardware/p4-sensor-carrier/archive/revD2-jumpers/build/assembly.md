# Rev D2 — lightweight protection soldering guide

**Ground correction:** user confirmed the fuel sender is vehicle-grounded. Keep that ground and leave carrier J2/2 unused. J4/2 now connects to ground only through R15; never bypass R15. This limits the added carrier return path, not all external vehicle fault current.

Use isolated-pad perfboard with at least 30 columns × 22 rows on a 2.54 mm grid. The usable hole grid spans 73.66 × 53.34 mm; allow board-edge margin. An 80 × 60 mm blank fits only if it actually has this many holes; a 90 × 70 mm blank is easier to source.
**Soldering release:** the specified bench board can be assembled now. Shared ground is an explicit external power-wiring requirement in [GROUNDING.md](../GROUNDING.md); the direct pad/H4 mapping is in [CONNECTIONS.md](../CONNECTIONS.md); the hole map is unchanged. Ground-drop checks are post-assembly commissioning, not a request to characterize the known Miata sender before soldering.
Mark C1R1 at upper-left on the component face. It is upper-right on the mirrored solder face. All parts face up; insulated lap-soldered jumpers run below.

P1 connects to the P4 with SIX wires: 3V3→labelled 3V3 OUTPUT solder pad; GND→H4 pin3; SDA→H4 pin25/GPIO15; SCL→H4 pin26/GPIO16; MODE→H4 pin21/GPIO19; SPARE→H4 pin20/GPIO26. P1.NC has NO WIRE. Use the regular male H4 header with insulated female-ended leads. No ribbon/breakout is used. H4 pin20 is GPIO26, NOT the former FFC 3.3V pin20; H4 pins1/2 are5V and are unused. Brake enters ADS1115 A2; do not connect it to GPIO14/H4 pin28. U1 is a labelled connection row for a short harness to the existing separately supported ADC module.

Fit R1–R7, R11–R15, C1–C4 and D1/D2. R8 and D3 stay empty. R9/R10 fit only if needed. The three 100k/1.50k dividers, the 330Ω bleed and the 2.20k brake-return resistor MUST be 1% metal film, temperature coefficient ≤100ppm/°C, rated −40..+125°C or wider; all resistors ≥¼ W. Use Vishay MRS16000C2201FCT00 (0.4W at70°C) for R15 or an equivalent rated to dissipate at least0.119W at its actual local ambient after derating. Other 1k/10k parts may be 5% and reused. Axial body ≤6.5 ×3 mm, 10.16 mm lead spacing; capacitors 100nF ≥10V, 5.08mm spacing. Use Vishay 1N4148-TAP for the stated leakage budget. The black band goes to its K hole.

## Placement

| Part | Value | Hole assignments |
|---|---|---|
| P1 | 3V3 OUTPUT pad plus H4 wires | 3V3=C22R2 (3V3); GND=C23R2 (GND); SDA=C24R2 (SDA); SCL=C25R2 (SCL); NC=C26R2 (NC); MODE=C27R2 (MODE); SPARE=C28R2 (SPARE) |
| U1 | short wires to existing ADS1115 labels | VDD=C3R2 (3V3); GND=C4R2 (GND); SCL=C5R2 (SCL); SDA=C6R2 (SDA); ADDR=C7R2 (GND); ALRT=C8R2 (NC); A0=C9R2 (ADC0); A1=C10R2 (ADC1); A2=C11R2 (ADC2); A3=C12R2 (NC) |
| J2 | FUEL / pin2 NC | 1=C3R21 (FUEL); 2=C4R21 (NC) |
| J3 | OIL (leave unplugged) | 1=C10R21 (OIL); 2=C11R21 (NC) |
| J4 | BRAKE FLUID | 1=C17R21 (BRAKE_SW); 2=C18R21 (BRAKE_RETURN) |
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
| R15 | 2.20k 1% metal-film | 1=C23R12 (BRAKE_RETURN); 2=C27R12 (GND) |
| C1 | 100nF ≥10V | 1=C3R4 (3V3); 2=C5R4 (GND) |

## Underside wiring

[Complete wiring and solder-point drawing](solder-wiring.svg) · [Interactive wiring layers](viewer.html). Gold marks are solder joints; colored lines are insulated jumpers. Wire crossings have no connection. The lines specify endpoints; dress the actual wires around exposed joints.

G1–G14 form one continuous ground wire from C3 to C16 on R6. V1–V9 form one continuous 3.3V wire from C20 to C28 on R6. Leave the gap empty. Every other wire is insulated; crossings are NOT joints. The conditional wires touching R8/D3 stay absent. Internal two-conductor checks exclude external pigtail terminations; prepare both wire ends before soldering a shared pad.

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
| W014 | GND | G1 [3, 6] | P1.GND [23, 2] | fit |
| W015 | GND | G2 [4, 6] | U1.GND [4, 2] | fit |
| W016 | GND | G3 [5, 6] | U1.ADDR [7, 2] | fit |
| W017 | GND | G4 [6, 6] | C1.2 [5, 4] | fit |
| W018 | GND | G5 [7, 6] | C2.2 [5, 19] | fit |
| W019 | GND | G6 [8, 6] | C3.2 [12, 19] | fit |
| W020 | GND | G7 [9, 6] | C4.2 [19, 19] | fit |
| W021 | GND | G8 [10, 6] | R11.2 [7, 17] | fit |
| W022 | GND | G9 [11, 6] | R12.2 [14, 17] | fit |
| W023 | GND | G10 [12, 6] | R13.2 [21, 17] | fit |
| W024 | GND | G11 [13, 6] | R15.2 [27, 12] | fit |
| W025 | GND | G12 [14, 6] | J11.2 [24, 21] | fit |
| W026 | GND | G13 [15, 6] | J12.2 [28, 21] | fit |
| W027 | GND | G14 [16, 6] | R14.2 [27, 8] | fit |
| W028 | 3V3 | V1 [20, 6] | V2 [21, 6] | V continuous bus |
| W029 | 3V3 | V2 [21, 6] | V3 [22, 6] | V continuous bus |
| W030 | 3V3 | V3 [22, 6] | V4 [23, 6] | V continuous bus |
| W031 | 3V3 | V4 [23, 6] | V5 [24, 6] | V continuous bus |
| W032 | 3V3 | V5 [24, 6] | V6 [25, 6] | V continuous bus |
| W033 | 3V3 | V6 [25, 6] | V7 [26, 6] | V continuous bus |
| W034 | 3V3 | V7 [26, 6] | V8 [27, 6] | V continuous bus |
| W035 | 3V3 | V8 [27, 6] | V9 [28, 6] | V continuous bus |
| W036 | 3V3 | V1 [20, 6] | P1.3V3 [22, 2] | fit |
| W037 | 3V3 | V2 [21, 6] | U1.VDD [3, 2] | fit |
| W038 | 3V3 | V3 [22, 6] | C1.1 [3, 4] | fit |
| W039 | 3V3 | V4 [23, 6] | R14.1 [23, 8] | fit |
| W040 | 3V3 | V5 [24, 6] | D1.A [3, 10] | fit |
| W041 | 3V3 | V6 [25, 6] | D2.A [17, 10] | fit |
| W042 | 3V3 | V7 [26, 6] | D3.A [10, 10] | D3 |
| W043 | 3V3 | V8 [27, 6] | R9.1 [3, 8] | R9 |
| W044 | 3V3 | V9 [28, 6] | R10.1 [10, 8] | R10 |
| W045 | SDA | P1.SDA [24, 2] | U1.SDA [6, 2] | fit |
| W046 | SDA | U1.SDA [6, 2] | R9.2 [7, 8] | R9 |
| W047 | SCL | P1.SCL [25, 2] | U1.SCL [5, 2] | fit |
| W048 | SCL | U1.SCL [5, 2] | R10.2 [14, 8] | R10 |
| W049 | MODE | P1.MODE [27, 2] | R5.1 [23, 16] | fit |
| W050 | SPARE | P1.SPARE [28, 2] | R6.1 [23, 18] | fit |
| W051 | ADC0 | U1.A0 [9, 2] | R2.2 [7, 15] | fit |
| W052 | ADC0 | R2.2 [7, 15] | R11.1 [3, 17] | fit |
| W053 | ADC0 | R11.1 [3, 17] | C2.1 [3, 19] | fit |
| W054 | ADC1 | U1.A1 [10, 2] | R3.2 [14, 15] | fit |
| W055 | ADC1 | R3.2 [14, 15] | R12.1 [10, 17] | fit |
| W056 | ADC1 | R12.1 [10, 17] | C3.1 [10, 19] | fit |
| W057 | ADC2 | U1.A2 [11, 2] | R4.2 [21, 15] | fit |
| W058 | ADC2 | R4.2 [21, 15] | R13.1 [17, 17] | fit |
| W059 | ADC2 | R13.1 [17, 17] | C4.1 [17, 19] | fit |
| W060 | FUEL | J2.1 [3, 21] | R1.2 [7, 12] | fit |
| W061 | FUEL | R1.2 [7, 12] | R2.1 [3, 15] | fit |
| W062 | OIL | J3.1 [10, 21] | R3.1 [10, 15] | fit |
| W063 | OIL | R3.1 [10, 15] | R8.2 [14, 12] | R8 |
| W064 | BRAKE_SW | J4.1 [17, 21] | R4.1 [17, 15] | fit |
| W065 | BRAKE_SW | R4.1 [17, 15] | R7.2 [21, 12] | fit |
| W066 | BRAKE_RETURN | J4.2 [18, 21] | R15.1 [23, 12] | fit |
| W067 | MODE_SW | J11.1 [23, 21] | R5.2 [27, 16] | fit |
| W068 | SPARE_SW | J12.1 [27, 21] | R6.2 [27, 18] | fit |
| W069 | FUEL_BIAS | D1.K [7, 10] | R1.1 [3, 12] | fit |
| W070 | BRAKE_BIAS | D2.K [21, 10] | R7.1 [17, 12] | fit |
| W071 | OIL_BIAS | D3.K [14, 10] | R8.1 [10, 12] | R8 |

## Bench checks

First identify the actual 3V3 OUTPUT pad by its silkscreen and measure it relative to H4 GND with the carrier detached; unplug all power before soldering its lead and add strain relief. Check continuity and polarity before carrier power, especially the diode bands, divider bottoms and R14 bleed. With the harness unplugged, J2/2 and J3/2 must be unwired; J4/2 to GND must measure about2.2kΩ. After assembly, install the shared-ground power arrangement in [GROUNDING.md](../GROUNDING.md). With power removed verify continuity through the actual electrical ground pins; with power on measure ground offset under load before trusting fuel readings. These are commissioning checks, not pre-solder layout decisions. Use 3.3V current-limited bench power with BOTH display and vehicle disconnected first. For a normal fuel substitute test, connect the resistor between J2/1 and fixture ground/P1.GND, NOT unused J2/2; remove it before positive-fault tests. Local button contacts and carrier/ADC mounting must be isolated from chassis so they do not create a second power-return path. Confirm the ADC module local supply bypass and pull-ups. See [the electrical guide](../README.md) for staged normal-input and positive-fault validation, common-ground/offset checks, firmware gain changes, and the explicit exclusion of negative faults. Never connect actual sensors/switches during fault tests.
