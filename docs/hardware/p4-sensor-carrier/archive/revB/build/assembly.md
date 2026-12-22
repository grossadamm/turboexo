# Rev B perfboard assembly

Use one Roth RE200-LF with 61 columns and 38 rows at 2.54 mm pitch. Populate the
component face and solder on the isolated copper pads on the back. Use the part
numbers in [PARTS.md](../PARTS.md) and the [Rev B electrical design](../README.md).

- [Interactive wire-by-wire viewer](viewer.html)
- [Component-face placement](component-view.svg)
- [Solder-face pad map](solder-view.svg)
- [Machine-readable placement and jumper list](placement.json)
- [Placement and connectivity check results](checks.json)

This guide covers assembly of a controlled bench prototype. Check mechanical
fit and perform the [electrical qualification](../README.md#bench-qualification-before-vehicle-use)
before connecting the carrier to the display or vehicle.

## Mark the board and dry-fit the parts

1. With the blank component face up, choose a long edge as the top. Count every
   grid hole, starting with **C01R01 at upper left**. Mark this location on both
   faces and double-mark C61R01 at upper right on the component side. The
   solder view flips left and right. C01R01 appears at upper right on that view.
   Keep your added marks through the build and use these coordinates instead
   of the board's printed numbering.
2. Use the outlines to verify the purchased part bodies and all leads before
   soldering. Fit the carrier in mechanically supported, insulated edge clips
   with access for all cable plugs and at least 10 mm under the copper face for
   jumpers and strain relief. Keep top access for mating and for airflow around
   RE0 and RT0–RT2. Fit these four 2 W resistors on formed leads with at least
   4 mm under their bodies. Keep adjacent insulation clear of their hot bodies.
3. Populate the assembled semiconductor adapters and the remaining components
   from the placement table. Leave all 21 optional bias parts off. Leave R_SDA
   and R_SCL off until the breakout's effective pull-up on each line is known.
   When a resistor is needed, install its two marked wires as well as the resistor.
4. The J1 carrier header is vertical male. Mate it through a female-ended,
   pin-for-pin cable to the P4 H4 header. On this board J1 odd pins occupy R03,
   even pins R04, and both rows count from C24 toward C38 on the component face.
   These selected connectors are unkeyed bench connections, not reverse-proof.
   With the cable off both boards, meter all 30 contacts N-to-N and check for
   shorts between different contacts. Mark pin 1 at both ends. Before every
   power-up verify the orientation, full seating of both rows and no row offset;
   then retain the cable against movement. On the official 4D rear view with USB
   connectors along the top, H4 pin 1 is bottom right, pin 2 bottom left; odd
   pins rise up the right column. Check IO2/IO3 beside top pins 29/30 and
   IO6/IO14 beside pins 27/28 on the actual module. Do not transfer this
   orientation to the carrier drawing: its orientation is defined above.
   Independently verify J5 from user FFC
   20/21. These are display supply taps. Do not attach a second supply while
   the display is connected.
5. Fit the small vertical headers on the component face. Label each connector
   and the pin 1 end on the board and cable. The specified plugs are unkeyed;
   inspect their orientation before power and use strain relief. Keep J5 power
   separately labelled and retained so it is not swapped with a field plug. The U1 location is a 1×10 header for a short wired
   harness to the separately supported ADS1115 module. Its pad names specify the
   harness conductors. Confirm the module's own pinout and actual VDD before
   attaching it. Leave ALRT open. The J3 return remains unconnected.

## Fit and inspect the semiconductor adapters

Orient the adapters by their pad pattern, **as seen on the component face**.
Build and check each on the bench before installing it. Touch the meter probes
to the actual semiconductor lead and corresponding adapter post, and check
neighboring posts for bridges. Leave every reserved post unwired.

For Artekit use two Harwin M20-9990446 strips per adapter (14 strips total).
The plastic collars sit BETWEEN adapter and perfboard: short 3 mm tails point
UP through the adapter and solder on its component face; long 6.1 mm posts
point DOWN through the perfboard. Do not try to pass the short tails through
both boards. Trim excess below the perfboard only after soldering, leaving
about 1.5–2 mm for the lap joints. See PARTS.md for the separate adapter methods.

Order PA0005 and IPC0142 with “Unassembled, Pins Included” and “Machine Pin”
(MPH100IMP40M-G-V-SM). Solder the IC first. Cut those surface-mount header
strips to length and solder them to the adapter's bottom pads using the supplied
spacing jig. Check the assembled tails in unused perfboard holes at the
specified row spacing. [Chip Quik pin assembly instructions](https://www.proto-advantage.com/store/datasheets/AN0002.pdf)

- **U2, PA0005** — Pin 1 is C18R16. Left pins 1–8 run down. Right pins 16–9 run
  down. IC pins match adapter pins by number. Leave pin 12 unwired.
- **UO0–UO2, IPC0142** — Place the TLP383 GB rank on the middle two pairs of
  SOP pads with pin 1 on adapter pad 2. Install with adapter post 1 upper left.
  TLP383 pins 1 (LED anode), 3 (LED cathode), 4 (emitter) and 6 (collector)
  map to adapter posts 2, 3, 6 and 7. Keep posts 1, 4, 5 and 8 unwired.
- **DA-SOT23-3-X2** — Orient each board so the lone pad of the upper SOT23
  site is at left and the lone pad of the lower site is at right. Use the
  manufacturer's *Connections diagram (top view)* to confirm this orientation.
  Install each BAS116/BAT54 with pin 3 on that site's lone pad. The upper
  device is K at L1 and A at R2. The lower device is A at L3 and K at R4.
  Here L/R denote the component-face posts, numbered 1–4 downward. The
  tables list the two electrical designators assigned to each adapter.
- **UB0, TO-92** — Flat face toward the board's top edge, pins 1–2–3
  left to right at C12R36–C14R36. Form the leads for the 2.54 mm grid without
  loading the package. Verify against the TLVH431AILPR package drawing.
- **DZ0, axial Zener** — Install the cathode band at C21R37. Its anode is C17R37.

## Wire the solder face

1. Make the two distribution spines first. Each marked spine is one solid
   24 AWG tinned copper conductor laid straight across its listed row of pads.
   Solder it at every named tap, with the ends formed into its two end holes.
   Each subsection in the jumper list describes neighboring contacts on that
   same conductor. Keep the spine in its row and clear of every other pad.
   Use only one branch jumper at any spine tap.
2. Use insulated 26 AWG wire for the rail and ground branches and insulated
   28 AWG wire for other jumpers. Dress the wires to the named endpoints on the
   solder face, with only enough stripped wire for each joint. Lap-solder wire
   ends to the pad and exposed lead. Do not insert a jumper through a hole
   occupied by a component lead. At each component pad there are at most
   two jumper ends. Keep bare ends and solder clear of neighboring copper
   pads, whose nominal edge-to-edge gap is 0.34 mm. Cover each spine after
   continuity checks with insulating tape rated for the enclosure temperature.
   Keep all wire crossings insulated. Support the finished wiring so neither
   a harness pull nor a wire bundle can lift a solder pad.
3. Use the ground branches as listed. The fuel shunt, each vehicle switch
   clamp, the analog field returns, divider returns, the ADC and the switch
   decoupler each have separate connections to the entry spine. The ADC module
   ground enters only through U1.GND in the harness. Keep the field signal and
   its return together where practical. Run the U1 I²C wires short and together
   with a ground conductor, away from the fuel/shunt and vehicle switch wiring.
4. Before applying power, inspect every joint and check each listed net end
   to end with a meter. Meter between adjacent pads and across the rails for
   shorts, accounting for circuit elements that intentionally connect different
   nets. Check every NC in the placement file and the absence of continuity
   between J3/2 and the ground spine. Confirm all four pairs of MAX4712 NO
   and COM pins and the diode polarities against the electrical netlist.
   Isolate the bench fixture from the P4, ECU and vehicle harness during
   the initial [electrical checks](../README.md#bench-qualification-before-vehicle-use).

Before soldering a pad that takes two wires, locate both wire IDs and prepare
both ends. Complete and inspect that joint once, rather than repeatedly heating
it later. Work through one net at a time and continuity-test it before laying
another bundle over it. The wire lines in the viewer identify endpoints; dress
insulated runs around exposed joints. Do not add bare cross-board shortcuts.

## Manufacturer drawings

- [4D rear-view pin-1 landmarks](https://resources.4dsystems.com.au/datasheets/esp32p4/img/ESP32-P4-Layout.webp)
- [Roth RE200-LF board geometry](https://www.roth-elektronik.com/pdf/en_RE200-LF.pdf)
- [Proto Advantage PA0005](https://www.proto-advantage.com/store/datasheets/PA0005.pdf)
- [Chip Quik IPC0142](https://www.chipquik.com/datasheets/IPC0142.pdf)
- [Artekit DA-SOT23-3-X2](https://www.artekit.eu/resources/da-sot23-3-x2/doc/DA-SOT23-3-X2.pdf)
- [Toshiba TLP383 pin and land pattern](https://toshiba.semicon-storage.com/info/docget.jsp?did=28831&prodName=TLP383)
- [TI TLVH431AILPR package drawing](https://www.ti.com/lit/ds/symlink/tlvh431a.pdf)

## Component placement

Each entry gives electrical pin, fixed grid coordinate and net. Pad names
follow the electrical netlist. See the physical pad tables for adapter IDs.

| Part | Implementation | Pin → hole (net) |
|---|---|---|
| J1 | Carrier 2×15 male, cable to P4 H4 | `1` → `C24R03` (HOST_5V)<br>`2` → `C24R04` (HOST_5V)<br>`3` → `C25R03` (GND)<br>`4` → `C25R04` (GND)<br>`5` → `C26R03` (NC)<br>`6` → `C26R04` (NC)<br>`7` → `C27R03` (NC)<br>`8` → `C27R04` (NC)<br>`9` → `C28R03` (NC)<br>`10` → `C28R04` (NC)<br>`11` → `C29R03` (NC)<br>`12` → `C29R04` (NC)<br>`13` → `C30R03` (NC)<br>`14` → `C30R04` (NC)<br>`15` → `C31R03` (NC)<br>`16` → `C31R04` (NC)<br>`17` → `C32R03` (DIG1)<br>`18` → `C32R04` (DIG2)<br>`19` → `C33R03` (REPLAY)<br>`20` → `C33R04` (SPARE_BTN)<br>`21` → `C34R03` (MODE)<br>`22` → `C34R04` (BRIGHTNESS)<br>`23` → `C35R03` (P4_TX)<br>`24` → `C35R04` (P4_RX)<br>`25` → `C36R03` (SDA)<br>`26` → `C36R04` (SCL)<br>`27` → `C37R03` (NC)<br>`28` → `C37R04` (BRAKE)<br>`29` → `C38R03` (NC)<br>`30` → `C38R04` (NC) |
| J5 | HOST 3.3V supply from user FFC | `1` → `C21R07` (HOST_3V3)<br>`2` → `C22R07` (GND) |
| J6 | UART 3.3V-side access ONLY | `1` → `C40R09` (P4_TX)<br>`2` → `C41R09` (P4_RX)<br>`3` → `C42R09` (GND) |
| U1 | 1×10 header to wired ADS1115 module | `VDD` → `C08R05` (HOST_3V3)<br>`GND` → `C09R05` (GND)<br>`ADDR` → `C12R05` (GND)<br>`SDA` → `C11R05` (SDA)<br>`SCL` → `C10R05` (SCL)<br>`ALRT` → `C13R05` (NC)<br>`A0` → `C14R05` (ADC0)<br>`A1` → `C15R05` (ADC1)<br>`A2` → `C16R05` (ADC2)<br>`A3` → `C17R05` (ADC3) |
| U2 | MAX4712ESE+ SOIC16 | `1` → `C18R16` (HOST_3V3)<br>`2` → `C18R17` (COM0)<br>`3` → `C18R18` (SENSE0)<br>`4` → `C18R19` (GND)<br>`5` → `C18R20` (GND)<br>`6` → `C18R21` (SENSE3)<br>`7` → `C18R22` (COM3)<br>`8` → `C18R23` (HOST_3V3)<br>`9` → `C21R23` (HOST_3V3)<br>`10` → `C21R22` (COM2)<br>`11` → `C21R21` (SENSE2)<br>`12` → `C21R20` (NC)<br>`13` → `C21R19` (HOST_3V3)<br>`14` → `C21R18` (SENSE1)<br>`15` → `C21R17` (COM1)<br>`16` → `C21R16` (HOST_3V3) |
| R_BLEED3 | 680R 0.25W | `1` → `C24R09` (HOST_3V3)<br>`2` → `C27R09` (GND) |
| R_BLEED5 | 10k 0.25W | `1` → `C28R09` (HOST_5V)<br>`2` → `C31R09` (GND) |
| C_U1 | 100n | `1` → `C08R07` (HOST_3V3)<br>`2` → `C10R07` (GND) |
| C_U2 | 100n | `1` → `C19R25` (HOST_3V3)<br>`2` → `C21R25` (GND) |
| C_BULK | 1u | `1` → `C24R11` (HOST_3V3)<br>`2` → `C26R11` (GND) |
| R_SDA | 4.7k if required | `1` → `C15R02` (HOST_3V3)<br>`2` → `C18R02` (SDA) |
| R_SCL | 4.7k if required | `1` → `C15R08` (HOST_3V3)<br>`2` → `C18R08` (SCL) |
| J2 | FUEL | `1` → `C02R27` (RAW0)<br>`2` → `C03R27` (GND) |
| RA0 | 20.0k 0.1% 0.25W | `1` → `C05R27` (RAW0)<br>`2` → `C08R27` (SENSE0) |
| RB0 | 10.0k 0.1% 0.25W | `1` → `C10R27` (SENSE0)<br>`2` → `C13R27` (GND) |
| CA0 | 100n X7R 25V | `1` → `C10R29` (SENSE0)<br>`2` → `C12R29` (GND) |
| RC0 | 1.00k 1% | `1` → `C16R12` (COM0)<br>`2` → `C19R12` (ADC0) |
| RD0 | 1M 1% | `1` → `C16R14` (ADC0)<br>`2` → `C19R14` (GND) |
| DB0 | BAS116 on AD_BIAS | `A` → `C08R35` (HOST_3V3)<br>`K` → `C05R34` (FEED0) |
| RF0 | 100R 1% 0.5W | `1` → `C16R34` (FEED0)<br>`2` → `C20R34` (BIAS0) |
| UB0 | TLVH431AILPR TO92 | `1` → `C12R36` (BIAS0)<br>`2` → `C13R36` (GND)<br>`3` → `C14R36` (REF0) |
| RR0 | 33k 1% | `1` → `C11R33` (BIAS0)<br>`2` → `C14R33` (REF0) |
| DN0 | BAT54 on AD_BIAS | `A` → `C05R36` (GND)<br>`K` → `C08R37` (BIAS0) |
| DZ0 | 1N5231B | `A` → `C17R37` (GND)<br>`K` → `C21R37` (BIAS0) |
| RE0 | 1.00k 1% 2W flameproof | `1` → `C10R31` (BIAS0)<br>`2` → `C02R31` (RAW0) |
| J3 | OIL_TEMP | `1` → `C02R12` (RAW1)<br>`2` → `C03R12` (NC) |
| RA1 | 20.0k 0.1% 0.25W | `1` → `C05R12` (RAW1)<br>`2` → `C08R12` (SENSE1) |
| RB1 | 10.0k 0.1% 0.25W | `1` → `C10R12` (SENSE1)<br>`2` → `C13R12` (GND) |
| CA1 | 100n X7R 25V | `1` → `C10R14` (SENSE1)<br>`2` → `C12R14` (GND) |
| RC1 | 1.00k 1% | `1` → `C24R13` (COM1)<br>`2` → `C27R13` (ADC1) |
| RD1 | 1M 1% | `1` → `C24R15` (ADC1)<br>`2` → `C27R15` (GND) |
| J7 | ANALOG_SPARE1 | `1` → `C02R22` (RAW2)<br>`2` → `C03R22` (GND) |
| RA2 | 20.0k 0.1% 0.25W | `1` → `C05R22` (RAW2)<br>`2` → `C08R22` (SENSE2) |
| RB2 | 10.0k 0.1% 0.25W | `1` → `C10R22` (SENSE2)<br>`2` → `C13R22` (GND) |
| CA2 | 100n X7R 25V | `1` → `C10R24` (SENSE2)<br>`2` → `C12R24` (GND) |
| RC2 | 1.00k 1% | `1` → `C24R20` (COM2)<br>`2` → `C27R20` (ADC2) |
| RD2 | 1M 1% | `1` → `C24R22` (ADC2)<br>`2` → `C27R22` (GND) |
| J8 | ANALOG_SPARE2 | `1` → `C02R17` (RAW3)<br>`2` → `C03R17` (GND) |
| RA3 | 20.0k 0.1% 0.25W | `1` → `C05R17` (RAW3)<br>`2` → `C08R17` (SENSE3) |
| RB3 | 10.0k 0.1% 0.25W | `1` → `C10R17` (SENSE3)<br>`2` → `C13R17` (GND) |
| CA3 | 100n X7R 25V | `1` → `C10R19` (SENSE3)<br>`2` → `C12R19` (GND) |
| RC3 | 1.00k 1% | `1` → `C14R25` (COM3)<br>`2` → `C17R25` (ADC3) |
| RD3 | 1M 1% | `1` → `C14R27` (ADC3)<br>`2` → `C17R27` (GND) |
| J4 | dry contact ONLY | `1` → `C59R12` (SW0)<br>`2` → `C60R12` (GND) |
| DS0 | BAS116 on AD_DS_DR0 | `A` → `C48R12` (HOST_5V)<br>`K` → `C45R11` (WET0) |
| RS0 | 330R 1% 0.5W | `1` → `C45R17` (WET0)<br>`2` → `C49R17` (LED0) |
| UO0 | TLP383 GB rank SO6L | `1` → `C34R12` (LED0)<br>`3` → `C34R13` (X0)<br>`4` → `C40R13` (GND)<br>`6` → `C40R12` (BRAKE) |
| DR0 | BAS116 on AD_DS_DR0 | `A` → `C45R13` (X0)<br>`K` → `C48R14` (LED0) |
| DG0 | BAT54 on AD_DG_DT0 | `A` → `C56R12` (GND)<br>`K` → `C53R11` (X0) |
| RT0 | 1.00k 1% 2W flameproof | `1` → `C50R17` (X0)<br>`2` → `C58R17` (TERM0) |
| DT0 | BAS116 on AD_DG_DT0 | `A` → `C53R13` (TERM0)<br>`K` → `C56R14` (SW0) |
| RP0 | 13k 1% | `1` → `C35R17` (HOST_3V3)<br>`2` → `C38R17` (BRAKE) |
| J9 | dry contact ONLY | `1` → `C59R22` (SW1)<br>`2` → `C60R22` (GND) |
| DS1 | BAS116 on AD_DS_DR1 | `A` → `C48R22` (HOST_5V)<br>`K` → `C45R21` (WET1) |
| RS1 | 330R 1% 0.5W | `1` → `C45R27` (WET1)<br>`2` → `C49R27` (LED1) |
| UO1 | TLP383 GB rank SO6L | `1` → `C34R22` (LED1)<br>`3` → `C34R23` (X1)<br>`4` → `C40R23` (GND)<br>`6` → `C40R22` (DIG1) |
| DR1 | BAS116 on AD_DS_DR1 | `A` → `C45R23` (X1)<br>`K` → `C48R24` (LED1) |
| DG1 | BAT54 on AD_DG_DT1 | `A` → `C56R22` (GND)<br>`K` → `C53R21` (X1) |
| RT1 | 1.00k 1% 2W flameproof | `1` → `C50R27` (X1)<br>`2` → `C58R27` (TERM1) |
| DT1 | BAS116 on AD_DG_DT1 | `A` → `C53R23` (TERM1)<br>`K` → `C56R24` (SW1) |
| RP1 | 13k 1% | `1` → `C35R27` (HOST_3V3)<br>`2` → `C38R27` (DIG1) |
| J10 | dry contact ONLY | `1` → `C59R32` (SW2)<br>`2` → `C60R32` (GND) |
| DS2 | BAS116 on AD_DS_DR2 | `A` → `C48R32` (HOST_5V)<br>`K` → `C45R31` (WET2) |
| RS2 | 330R 1% 0.5W | `1` → `C45R37` (WET2)<br>`2` → `C49R37` (LED2) |
| UO2 | TLP383 GB rank SO6L | `1` → `C34R32` (LED2)<br>`3` → `C34R33` (X2)<br>`4` → `C40R33` (GND)<br>`6` → `C40R32` (DIG2) |
| DR2 | BAS116 on AD_DS_DR2 | `A` → `C45R33` (X2)<br>`K` → `C48R34` (LED2) |
| DG2 | BAT54 on AD_DG_DT2 | `A` → `C56R32` (GND)<br>`K` → `C53R31` (X2) |
| RT2 | 1.00k 1% 2W flameproof | `1` → `C50R37` (X2)<br>`2` → `C58R37` (TERM2) |
| DT2 | BAS116 on AD_DG_DT2 | `A` → `C53R33` (TERM2)<br>`K` → `C56R34` (SW2) |
| RP2 | 13k 1% | `1` → `C35R37` (HOST_3V3)<br>`2` → `C38R37` (DIG2) |
| J11 | local dash button, no vehicle voltage | `1` → `C43R02` (BTN0)<br>`2` → `C44R02` (GND) |
| RL0 | 10k 1% | `1` → `C43R04` (HOST_3V3)<br>`2` → `C46R04` (MODE) |
| RK0 | 1k 1% | `1` → `C43R06` (MODE)<br>`2` → `C46R06` (BTN0) |
| J12 | local dash button, no vehicle voltage | `1` → `C48R02` (BTN1)<br>`2` → `C49R02` (GND) |
| RL1 | 10k 1% | `1` → `C48R04` (HOST_3V3)<br>`2` → `C51R04` (SPARE_BTN) |
| RK1 | 1k 1% | `1` → `C48R06` (SPARE_BTN)<br>`2` → `C51R06` (BTN1) |
| J13 | local dash button, no vehicle voltage | `1` → `C53R02` (BTN2)<br>`2` → `C54R02` (GND) |
| RL2 | 10k 1% | `1` → `C53R04` (HOST_3V3)<br>`2` → `C56R04` (BRIGHTNESS) |
| RK2 | 1k 1% | `1` → `C53R06` (BRIGHTNESS)<br>`2` → `C56R06` (BTN2) |
| J14 | local dash button, no vehicle voltage | `1` → `C58R02` (BTN3)<br>`2` → `C59R02` (GND) |
| RL3 | 10k 1% | `1` → `C58R04` (HOST_3V3)<br>`2` → `C61R04` (REPLAY) |
| RK3 | 1k 1% | `1` → `C58R06` (REPLAY)<br>`2` → `C61R06` (BTN3) |

Omit `DB1`, `RF1`, `UB1`, `RR1`, `DN1`, `DZ1`, `RE1`, `DB2`, `RF2`, `UB2`, `RR2`, `DN2`, `DZ2`, `RE2`, `DB3`, `RF3`, `UB3`, `RR3`, `DN3`, `DZ3`, `RE3`.

## Adapter posts

These post numbers follow the component face. All NC posts remain unwired.

| Adapter | Physical post → hole (electrical pin) |
|---|---|
| U2 (PA0005) | `1` → `C18R16` (U2.1)<br>`2` → `C18R17` (U2.2)<br>`3` → `C18R18` (U2.3)<br>`4` → `C18R19` (U2.4)<br>`5` → `C18R20` (U2.5)<br>`6` → `C18R21` (U2.6)<br>`7` → `C18R22` (U2.7)<br>`8` → `C18R23` (U2.8)<br>`16` → `C21R16` (U2.16)<br>`15` → `C21R17` (U2.15)<br>`14` → `C21R18` (U2.14)<br>`13` → `C21R19` (U2.13)<br>`12` → `C21R20` (U2.12)<br>`11` → `C21R21` (U2.11)<br>`10` → `C21R22` (U2.10)<br>`9` → `C21R23` (U2.9) |
| AD_BIAS (DA-SOT23-3-X2) | `L1` → `C05R34` (DB0.K)<br>`L2` → `C05R35` (NC)<br>`L3` → `C05R36` (DN0.A)<br>`L4` → `C05R37` (NC)<br>`R1` → `C08R34` (NC)<br>`R2` → `C08R35` (DB0.A)<br>`R3` → `C08R36` (NC)<br>`R4` → `C08R37` (DN0.K) |
| UO0 (IPC0142) | `1` → `C34R11` (NC)<br>`2` → `C34R12` (UO0.1)<br>`3` → `C34R13` (UO0.3)<br>`4` → `C34R14` (NC)<br>`8` → `C40R11` (NC)<br>`7` → `C40R12` (UO0.6)<br>`6` → `C40R13` (UO0.4)<br>`5` → `C40R14` (NC) |
| AD_DS_DR0 (DA-SOT23-3-X2) | `L1` → `C45R11` (DS0.K)<br>`L2` → `C45R12` (NC)<br>`L3` → `C45R13` (DR0.A)<br>`L4` → `C45R14` (NC)<br>`R1` → `C48R11` (NC)<br>`R2` → `C48R12` (DS0.A)<br>`R3` → `C48R13` (NC)<br>`R4` → `C48R14` (DR0.K) |
| AD_DG_DT0 (DA-SOT23-3-X2) | `L1` → `C53R11` (DG0.K)<br>`L2` → `C53R12` (NC)<br>`L3` → `C53R13` (DT0.A)<br>`L4` → `C53R14` (NC)<br>`R1` → `C56R11` (NC)<br>`R2` → `C56R12` (DG0.A)<br>`R3` → `C56R13` (NC)<br>`R4` → `C56R14` (DT0.K) |
| UO1 (IPC0142) | `1` → `C34R21` (NC)<br>`2` → `C34R22` (UO1.1)<br>`3` → `C34R23` (UO1.3)<br>`4` → `C34R24` (NC)<br>`8` → `C40R21` (NC)<br>`7` → `C40R22` (UO1.6)<br>`6` → `C40R23` (UO1.4)<br>`5` → `C40R24` (NC) |
| AD_DS_DR1 (DA-SOT23-3-X2) | `L1` → `C45R21` (DS1.K)<br>`L2` → `C45R22` (NC)<br>`L3` → `C45R23` (DR1.A)<br>`L4` → `C45R24` (NC)<br>`R1` → `C48R21` (NC)<br>`R2` → `C48R22` (DS1.A)<br>`R3` → `C48R23` (NC)<br>`R4` → `C48R24` (DR1.K) |
| AD_DG_DT1 (DA-SOT23-3-X2) | `L1` → `C53R21` (DG1.K)<br>`L2` → `C53R22` (NC)<br>`L3` → `C53R23` (DT1.A)<br>`L4` → `C53R24` (NC)<br>`R1` → `C56R21` (NC)<br>`R2` → `C56R22` (DG1.A)<br>`R3` → `C56R23` (NC)<br>`R4` → `C56R24` (DT1.K) |
| UO2 (IPC0142) | `1` → `C34R31` (NC)<br>`2` → `C34R32` (UO2.1)<br>`3` → `C34R33` (UO2.3)<br>`4` → `C34R34` (NC)<br>`8` → `C40R31` (NC)<br>`7` → `C40R32` (UO2.6)<br>`6` → `C40R33` (UO2.4)<br>`5` → `C40R34` (NC) |
| AD_DS_DR2 (DA-SOT23-3-X2) | `L1` → `C45R31` (DS2.K)<br>`L2` → `C45R32` (NC)<br>`L3` → `C45R33` (DR2.A)<br>`L4` → `C45R34` (NC)<br>`R1` → `C48R31` (NC)<br>`R2` → `C48R32` (DS2.A)<br>`R3` → `C48R33` (NC)<br>`R4` → `C48R34` (DR2.K) |
| AD_DG_DT2 (DA-SOT23-3-X2) | `L1` → `C53R31` (DG2.K)<br>`L2` → `C53R32` (NC)<br>`L3` → `C53R33` (DT2.A)<br>`L4` → `C53R34` (NC)<br>`R1` → `C56R31` (NC)<br>`R2` → `C56R32` (DG2.A)<br>`R3` → `C56R33` (NC)<br>`R4` → `C56R34` (DT2.K) |

## Jumper list

Coordinates match on both faces. The two named spines are continuous
conductors. Each other row is one separate insulated jumper. Endpoints
are unordered for soldering. Conditional wires are installed only with
their corresponding pull-up resistors.

| Wire | Net | First endpoint | Second endpoint | Install |
|---|---|---|---|---|
| W001 | GND | `C24R07` G_H4 | `C25R07` G_FFC | GND spine |
| W002 | GND | `C25R07` G_FFC | `C26R07` G_ADC | GND spine |
| W003 | GND | `C26R07` G_ADC | `C27R07` G_DIVIDERS | GND spine |
| W004 | GND | `C27R07` G_DIVIDERS | `C28R07` G_ANALOG_FIELD | GND spine |
| W005 | GND | `C28R07` G_ANALOG_FIELD | `C29R07` G_FUEL | GND spine |
| W006 | GND | `C29R07` G_FUEL | `C30R07` G_BRAKE | GND spine |
| W007 | GND | `C30R07` G_BRAKE | `C31R07` G_DIG1 | GND spine |
| W008 | GND | `C31R07` G_DIG1 | `C32R07` G_DIG2 | GND spine |
| W009 | GND | `C32R07` G_DIG2 | `C33R07` G_LOGIC | GND spine |
| W010 | GND | `C33R07` G_LOGIC | `C34R07` G_BLEEDS | GND spine |
| W011 | GND | `C34R07` G_BLEEDS | `C35R07` G_SWITCH | GND spine |
| W012 | GND | `C35R07` G_SWITCH | `C36R07` G_BULK | GND spine |
| W013 | HOST_3V3 | `C14R09` P_SWITCH_CTRL | `C15R09` P_BULK | 3.3 V spine |
| W014 | HOST_3V3 | `C15R09` P_BULK | `C16R09` P_SWITCH | 3.3 V spine |
| W015 | HOST_3V3 | `C16R09` P_SWITCH | `C17R09` P_SCL | 3.3 V spine |
| W016 | HOST_3V3 | `C17R09` P_SCL | `C18R09` P_SDA | 3.3 V spine |
| W017 | HOST_3V3 | `C18R09` P_SDA | `C19R09` P_LOGIC | 3.3 V spine |
| W018 | HOST_3V3 | `C19R09` P_LOGIC | `C20R09` P_ADC | 3.3 V spine |
| W019 | HOST_3V3 | `C20R09` P_ADC | `C21R09` P_FFC | 3.3 V spine |
| W020 | HOST_3V3 | `C21R09` P_FFC | `C22R09` P_FUEL | 3.3 V spine |
| W021 | HOST_3V3 | `C22R09` P_FUEL | `C23R09` P_BLEED | 3.3 V spine |
| W022 | GND | `C24R07` G_H4 | `C25R04` J1.4 | Always |
| W023 | GND | `C25R04` J1.4 | `C25R03` J1.3 | Always |
| W024 | GND | `C25R07` G_FFC | `C22R07` J5.2 | Always |
| W025 | GND | `C26R07` G_ADC | `C09R05` U1.GND | Always |
| W026 | GND | `C09R05` U1.GND | `C10R07` C_U1.2 | Always |
| W027 | GND | `C10R07` C_U1.2 | `C12R05` U1.ADDR | Always |
| W028 | GND | `C12R05` U1.ADDR | `C27R15` RD1.2 | Always |
| W029 | GND | `C27R15` RD1.2 | `C27R22` RD2.2 | Always |
| W030 | GND | `C27R22` RD2.2 | `C17R27` RD3.2 | Always |
| W031 | GND | `C17R27` RD3.2 | `C19R14` RD0.2 | Always |
| W032 | GND | `C27R07` G_DIVIDERS | `C13R12` RB1.2 | Always |
| W033 | GND | `C13R12` RB1.2 | `C12R14` CA1.2 | Always |
| W034 | GND | `C12R14` CA1.2 | `C13R17` RB3.2 | Always |
| W035 | GND | `C13R17` RB3.2 | `C12R19` CA3.2 | Always |
| W036 | GND | `C12R19` CA3.2 | `C13R22` RB2.2 | Always |
| W037 | GND | `C13R22` RB2.2 | `C12R24` CA2.2 | Always |
| W038 | GND | `C12R24` CA2.2 | `C13R27` RB0.2 | Always |
| W039 | GND | `C13R27` RB0.2 | `C12R29` CA0.2 | Always |
| W040 | GND | `C28R07` G_ANALOG_FIELD | `C03R17` J8.2 | Always |
| W041 | GND | `C03R17` J8.2 | `C03R22` J7.2 | Always |
| W042 | GND | `C29R07` G_FUEL | `C03R27` J2.2 | Always |
| W043 | GND | `C03R27` J2.2 | `C13R36` UB0.2 | Always |
| W044 | GND | `C13R36` UB0.2 | `C05R36` DN0.A | Always |
| W045 | GND | `C05R36` DN0.A | `C17R37` DZ0.A | Always |
| W046 | GND | `C30R07` G_BRAKE | `C60R12` J4.2 | Always |
| W047 | GND | `C60R12` J4.2 | `C56R12` DG0.A | Always |
| W048 | GND | `C31R07` G_DIG1 | `C60R22` J9.2 | Always |
| W049 | GND | `C60R22` J9.2 | `C56R22` DG1.A | Always |
| W050 | GND | `C32R07` G_DIG2 | `C60R32` J10.2 | Always |
| W051 | GND | `C60R32` J10.2 | `C56R32` DG2.A | Always |
| W052 | GND | `C33R07` G_LOGIC | `C42R09` J6.3 | Always |
| W053 | GND | `C42R09` J6.3 | `C40R13` UO0.4 | Always |
| W054 | GND | `C40R13` UO0.4 | `C40R23` UO1.4 | Always |
| W055 | GND | `C40R23` UO1.4 | `C40R33` UO2.4 | Always |
| W056 | GND | `C40R33` UO2.4 | `C44R02` J11.2 | Always |
| W057 | GND | `C44R02` J11.2 | `C49R02` J12.2 | Always |
| W058 | GND | `C49R02` J12.2 | `C54R02` J13.2 | Always |
| W059 | GND | `C54R02` J13.2 | `C59R02` J14.2 | Always |
| W060 | GND | `C34R07` G_BLEEDS | `C31R09` R_BLEED5.2 | Always |
| W061 | GND | `C31R09` R_BLEED5.2 | `C27R09` R_BLEED3.2 | Always |
| W062 | GND | `C35R07` G_SWITCH | `C18R19` U2.4 | Always |
| W063 | GND | `C18R19` U2.4 | `C18R20` U2.5 | Always |
| W064 | GND | `C18R20` U2.5 | `C21R25` C_U2.2 | Always |
| W065 | GND | `C36R07` G_BULK | `C26R11` C_BULK.2 | Always |
| W066 | HOST_3V3 | `C21R09` P_FFC | `C21R07` J5.1 | Always |
| W067 | HOST_3V3 | `C22R09` P_FUEL | `C08R35` DB0.A | Always |
| W068 | HOST_3V3 | `C23R09` P_BLEED | `C24R09` R_BLEED3.1 | Always |
| W069 | HOST_3V3 | `C18R09` P_SDA | `C15R02` R_SDA.1 | Only with R_SDA |
| W070 | HOST_3V3 | `C17R09` P_SCL | `C15R08` R_SCL.1 | Only with R_SCL |
| W071 | HOST_3V3 | `C15R09` P_BULK | `C24R11` C_BULK.1 | Always |
| W072 | HOST_3V3 | `C20R09` P_ADC | `C08R05` U1.VDD | Always |
| W073 | HOST_3V3 | `C08R05` U1.VDD | `C08R07` C_U1.1 | Always |
| W074 | HOST_3V3 | `C16R09` P_SWITCH | `C21R19` U2.13 | Always |
| W075 | HOST_3V3 | `C21R19` U2.13 | `C19R25` C_U2.1 | Always |
| W076 | HOST_3V3 | `C14R09` P_SWITCH_CTRL | `C18R16` U2.1 | Always |
| W077 | HOST_3V3 | `C18R16` U2.1 | `C21R16` U2.16 | Always |
| W078 | HOST_3V3 | `C21R16` U2.16 | `C21R23` U2.9 | Always |
| W079 | HOST_3V3 | `C21R23` U2.9 | `C18R23` U2.8 | Always |
| W080 | HOST_3V3 | `C19R09` P_LOGIC | `C35R17` RP0.1 | Always |
| W081 | HOST_3V3 | `C35R17` RP0.1 | `C35R27` RP1.1 | Always |
| W082 | HOST_3V3 | `C35R27` RP1.1 | `C35R37` RP2.1 | Always |
| W083 | HOST_3V3 | `C35R37` RP2.1 | `C43R04` RL0.1 | Always |
| W084 | HOST_3V3 | `C43R04` RL0.1 | `C48R04` RL1.1 | Always |
| W085 | HOST_3V3 | `C48R04` RL1.1 | `C53R04` RL2.1 | Always |
| W086 | HOST_3V3 | `C53R04` RL2.1 | `C58R04` RL3.1 | Always |
| W087 | HOST_5V | `C24R03` J1.1 | `C24R04` J1.2 | Always |
| W088 | HOST_5V | `C24R04` J1.2 | `C28R09` R_BLEED5.1 | Always |
| W089 | HOST_5V | `C28R09` R_BLEED5.1 | `C48R12` DS0.A | Always |
| W090 | HOST_5V | `C48R12` DS0.A | `C48R22` DS1.A | Always |
| W091 | HOST_5V | `C48R22` DS1.A | `C48R32` DS2.A | Always |
| W092 | SDA | `C36R03` J1.25 | `C11R05` U1.SDA | Always |
| W093 | SDA | `C11R05` U1.SDA | `C18R02` R_SDA.2 | Only with R_SDA |
| W094 | SCL | `C36R04` J1.26 | `C10R05` U1.SCL | Always |
| W095 | SCL | `C10R05` U1.SCL | `C18R08` R_SCL.2 | Only with R_SCL |
| W096 | ADC0 | `C14R05` U1.A0 | `C19R12` RC0.2 | Always |
| W097 | ADC0 | `C19R12` RC0.2 | `C16R14` RD0.1 | Always |
| W098 | ADC1 | `C15R05` U1.A1 | `C24R15` RD1.1 | Always |
| W099 | ADC1 | `C24R15` RD1.1 | `C27R13` RC1.2 | Always |
| W100 | ADC2 | `C16R05` U1.A2 | `C27R20` RC2.2 | Always |
| W101 | ADC2 | `C27R20` RC2.2 | `C24R22` RD2.1 | Always |
| W102 | ADC3 | `C14R27` RD3.1 | `C17R25` RC3.2 | Always |
| W103 | ADC3 | `C17R25` RC3.2 | `C17R05` U1.A3 | Always |
| W104 | BIAS0 | `C08R37` DN0.K | `C12R36` UB0.1 | Always |
| W105 | BIAS0 | `C12R36` UB0.1 | `C11R33` RR0.1 | Always |
| W106 | BIAS0 | `C11R33` RR0.1 | `C10R31` RE0.1 | Always |
| W107 | BIAS0 | `C10R31` RE0.1 | `C20R34` RF0.2 | Always |
| W108 | BIAS0 | `C20R34` RF0.2 | `C21R37` DZ0.K | Always |
| W109 | BRAKE | `C37R04` J1.28 | `C40R12` UO0.6 | Always |
| W110 | BRAKE | `C40R12` UO0.6 | `C38R17` RP0.2 | Always |
| W111 | BRIGHTNESS | `C34R04` J1.22 | `C53R06` RK2.1 | Always |
| W112 | BRIGHTNESS | `C53R06` RK2.1 | `C56R04` RL2.2 | Always |
| W113 | BTN0 | `C43R02` J11.1 | `C46R06` RK0.2 | Always |
| W114 | BTN1 | `C48R02` J12.1 | `C51R06` RK1.2 | Always |
| W115 | BTN2 | `C53R02` J13.1 | `C56R06` RK2.2 | Always |
| W116 | BTN3 | `C58R02` J14.1 | `C61R06` RK3.2 | Always |
| W117 | COM0 | `C16R12` RC0.1 | `C18R17` U2.2 | Always |
| W118 | COM1 | `C21R17` U2.15 | `C24R13` RC1.1 | Always |
| W119 | COM2 | `C21R22` U2.10 | `C24R20` RC2.1 | Always |
| W120 | COM3 | `C14R25` RC3.1 | `C18R22` U2.7 | Always |
| W121 | DIG1 | `C32R03` J1.17 | `C40R22` UO1.6 | Always |
| W122 | DIG1 | `C40R22` UO1.6 | `C38R27` RP1.2 | Always |
| W123 | DIG2 | `C32R04` J1.18 | `C40R32` UO2.6 | Always |
| W124 | DIG2 | `C40R32` UO2.6 | `C38R37` RP2.2 | Always |
| W125 | FEED0 | `C05R34` DB0.K | `C16R34` RF0.1 | Always |
| W126 | LED0 | `C34R12` UO0.1 | `C48R14` DR0.K | Always |
| W127 | LED0 | `C48R14` DR0.K | `C49R17` RS0.2 | Always |
| W128 | LED1 | `C34R22` UO1.1 | `C48R24` DR1.K | Always |
| W129 | LED1 | `C48R24` DR1.K | `C49R27` RS1.2 | Always |
| W130 | LED2 | `C34R32` UO2.1 | `C48R34` DR2.K | Always |
| W131 | LED2 | `C48R34` DR2.K | `C49R37` RS2.2 | Always |
| W132 | MODE | `C34R03` J1.21 | `C43R06` RK0.1 | Always |
| W133 | MODE | `C43R06` RK0.1 | `C46R04` RL0.2 | Always |
| W134 | P4_RX | `C35R04` J1.24 | `C41R09` J6.2 | Always |
| W135 | P4_TX | `C35R03` J1.23 | `C40R09` J6.1 | Always |
| W136 | RAW0 | `C02R27` J2.1 | `C05R27` RA0.1 | Always |
| W137 | RAW0 | `C05R27` RA0.1 | `C02R31` RE0.2 | Always |
| W138 | RAW1 | `C02R12` J3.1 | `C05R12` RA1.1 | Always |
| W139 | RAW2 | `C02R22` J7.1 | `C05R22` RA2.1 | Always |
| W140 | RAW3 | `C02R17` J8.1 | `C05R17` RA3.1 | Always |
| W141 | REF0 | `C14R33` RR0.2 | `C14R36` UB0.3 | Always |
| W142 | REPLAY | `C33R03` J1.19 | `C58R06` RK3.1 | Always |
| W143 | REPLAY | `C58R06` RK3.1 | `C61R04` RL3.2 | Always |
| W144 | SENSE0 | `C08R27` RA0.2 | `C10R27` RB0.1 | Always |
| W145 | SENSE0 | `C10R27` RB0.1 | `C10R29` CA0.1 | Always |
| W146 | SENSE0 | `C10R29` CA0.1 | `C18R18` U2.3 | Always |
| W147 | SENSE1 | `C08R12` RA1.2 | `C10R12` RB1.1 | Always |
| W148 | SENSE1 | `C10R12` RB1.1 | `C10R14` CA1.1 | Always |
| W149 | SENSE1 | `C10R14` CA1.1 | `C21R18` U2.14 | Always |
| W150 | SENSE2 | `C08R22` RA2.2 | `C10R22` RB2.1 | Always |
| W151 | SENSE2 | `C10R22` RB2.1 | `C10R24` CA2.1 | Always |
| W152 | SENSE2 | `C10R24` CA2.1 | `C21R21` U2.11 | Always |
| W153 | SENSE3 | `C08R17` RA3.2 | `C10R17` RB3.1 | Always |
| W154 | SENSE3 | `C10R17` RB3.1 | `C10R19` CA3.1 | Always |
| W155 | SENSE3 | `C10R19` CA3.1 | `C18R21` U2.6 | Always |
| W156 | SPARE_BTN | `C33R04` J1.20 | `C48R06` RK1.1 | Always |
| W157 | SPARE_BTN | `C48R06` RK1.1 | `C51R04` RL1.2 | Always |
| W158 | SW0 | `C56R14` DT0.K | `C59R12` J4.1 | Always |
| W159 | SW1 | `C56R24` DT1.K | `C59R22` J9.1 | Always |
| W160 | SW2 | `C56R34` DT2.K | `C59R32` J10.1 | Always |
| W161 | TERM0 | `C53R13` DT0.A | `C58R17` RT0.2 | Always |
| W162 | TERM1 | `C53R23` DT1.A | `C58R27` RT1.2 | Always |
| W163 | TERM2 | `C53R33` DT2.A | `C58R37` RT2.2 | Always |
| W164 | WET0 | `C45R11` DS0.K | `C45R17` RS0.1 | Always |
| W165 | WET1 | `C45R21` DS1.K | `C45R27` RS1.1 | Always |
| W166 | WET2 | `C45R31` DS2.K | `C45R37` RS2.1 | Always |
| W167 | X0 | `C34R13` UO0.3 | `C45R13` DR0.A | Always |
| W168 | X0 | `C45R13` DR0.A | `C50R17` RT0.1 | Always |
| W169 | X0 | `C50R17` RT0.1 | `C53R11` DG0.K | Always |
| W170 | X1 | `C34R23` UO1.3 | `C45R23` DR1.A | Always |
| W171 | X1 | `C45R23` DR1.A | `C50R27` RT1.1 | Always |
| W172 | X1 | `C50R27` RT1.1 | `C53R21` DG1.K | Always |
| W173 | X2 | `C34R33` UO2.3 | `C45R33` DR2.A | Always |
| W174 | X2 | `C45R33` DR2.A | `C50R37` RT2.1 | Always |
| W175 | X2 | `C50R37` RT2.1 | `C53R31` DG2.K | Always |
