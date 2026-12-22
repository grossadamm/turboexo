# Parts for the hand-soldered build

Use these parts with the `build/` placement, not a generic package with the same
name. The electronics stay Rev B; the physical build connects to H4 by a short
cable and therefore uses a **male header on the carrier**, not a female stacking
socket. All component bodies sit above the perfboard, all wiring below.

This is a mixed through-hole/adapter build. The small chips first solder onto the
specified adapters with flux and a fine iron tip; the adapters then solder into
the perfboard on 2.54 mm pins. It is not an all-through-hole semiconductor design.

## Board, adapters and ICs

| Item | Quantity | Exact choice and physical interface |
|---|---:|---|
| Perfboard | 1 | Roth Elektronik **RE200-LF**, 61 × 38 isolated pads, 2.54 mm grid, nominal 160 × 100 mm; single-sided FR4, 1 mm holes. No stripboard or solderless breadboard. |
| U2 | 1 | **MAX4712ESE+**, narrow SOIC16; Proto Advantage **PA0005** adapter, 17.78 × 20.32 mm, DIP16 pins 7.62 mm across and 2.54 mm along. Do not use the wide-SOIC adapter here. |
| UO0–UO2 | 3 | **TLP383(GB-TPL,E)** GB rank, SO6L; mapped adapter specified below. |
| Optical adapter | 3 | Chip Quik/Proto Advantage **IPC0142**, wide SOP8 → DIP8, PCB 25.40 × 10.16 mm, output rows 15.24 mm apart. Use the middle two pad pairs for the TLP383. |
| Diode adapters | 7 used; buy 2 four-packs | Artekit **DA-SOT23-3-X2**, two independent SOT23 positions per board; 12.70 × 12.07 mm, two four-pin rows 7.62 mm apart. |
| BAS116 | 10 | Nexperia **BAS116,215**. SOT23 pin 1=A, pin 2=NC, pin 3=K. |
| BAT54 | 4 | Nexperia **BAT54,215** single diode. Not BAT54A/C/S dual versions. Same 1=A, 2=NC, 3=K. |
| UB0 | 1 | TI **TLVH431AILPR**, TO92: numbered 1=cathode, 2=anode, 3=REF. Follow the drawing/pin numbers, not a remembered transistor pinout. |
| DZ0 | 1 | Vishay **1N5231B**, axial DO35; painted band is cathode K. |
| U1 | 1 | Existing blue ADS1115 breakout connected by its labelled pins through the U1 connection header. Mount the breakout separately: the layout does not assume the unknown module body's size. |

**Order the adapter pins explicitly.** For PA0005 and IPC0142 select
**“Unassembled, Pins Included” + “Machine Pin”** from Proto Advantage. This includes
the alignment spacer and **MPH100IMP40M-G-V-SM** underside SMT pin strips.
Their male portion is nominally 3.00 mm long and 0.45 mm diameter; through the
1.50 mm perfboard about 1.50 mm remains for the solder joint. Solder the chip first,
then the bottom-side pin strips with the supplied spacer as shown in
[AN0002](https://www.proto-advantage.com/store/datasheets/AN0002.pdf).
Do not substitute a pins-excluded order or ordinary through-hole stock for these
bottom SMT contacts. Distributor bundles may differ: verify the included pins.

For the seven Artekit adapters buy **14 Harwin M20-9990446 1×4 strips** (56 posts).
Install the strips with their **plastic collars underneath the adapter**, between
adapter and perfboard. The short **3.0 mm tails point UP through the adapter**;
solder them on the adapter's component face. The long **6.1 mm posts point DOWN
through the perfboard**. This uses separate sides of the collar for the two boards;
a single 3 mm tail cannot pass through both boards and leave soldering length.
After soldering the perfboard, trim excess below to about 1.5–2 mm, retaining
room for the specified lap joints. Dry-fit the actual adapter holes first.

Inspect and continuity-check every adapter post, including unused posts, before
fitting the adapter to the perfboard. Artekit and Proto Advantage require different
pin-mounting methods; do not interchange them.

### Optical adapter mapping — IPC0142 only

The TLP383 is a **four-lead SO6L**, not a DIP4. The IPC0142's wide SOP footprint
has 2.54 mm pitch, 0.80 mm-wide lands and 9.60 mm opposite land-centre spacing.
Toshiba's recommended row spacing is 9.50 mm; its flat feet lie within these
3 mm-long adapter lands. Centre the part on the middle two pad pairs and dry-fit
before heating. This is an intentional cross-package adapter use, not an assertion
that the adapter was sold specifically for TLP383.

| TLP383 lead | Function | IPC0142 DIP terminal |
|---:|---|---:|
| 1 | LED anode | 2 |
| 3 | LED cathode | 3 |
| 4 | Transistor emitter | 6 |
| 6 | Transistor collector | 7 |

Adapter terminals 1, 4, 5 and 8 are not connected to the chip. They still occupy
physical holes. The component-side orientation is notch/pin-1 end up: DIP left
row 1,2,3,4 downward; right row 8,7,6,5 downward. Verify pad-to-terminal continuity
on each bare adapter, then chip-lead-to-terminal continuity after soldering.

### Dual diode adapter mapping — Artekit only

Use the manufacturer's **Connections TOP view**: `SOT23-3` silk at the bottom,
upper footprint's single pad on the left. The dimensional outline figure is
mirrored relative to that view, so it is not the wiring reference.

| Position viewed from above | Connection |
|---|---|
| Left row top | Upper diode K |
| Left row second | Unused |
| Left row third | Lower diode A |
| Left row bottom | Lower diode pin 2, NC |
| Right row top | Upper diode pin 2, NC |
| Right row second | Upper diode A |
| Right row third | Unused |
| Right row bottom | Lower diode K |

Pair DB0/DN0 on one adapter; for each optical channel pair DS/DR and DG/DT on
two more adapters. Mixed BAS116/BAT54 pairs are deliberate; use the build table
for which chip occupies the upper versus lower footprint. Do not identify chip
orientation from the resistor-like printed body marking alone. Check pin 1 and
the footprint's lone pin-3 land.

## Resistors and capacitors

Quantities are for populated Rev B plus the two optional I²C pull-ups. All other
optional bias cells stay absent. The exact component counts/net assignments are
in `netlist.json`; the build guide supplies the pad coordinates.

| Value / role | Quantity | Exact manufacturer part | Lead spacing in build |
|---|---:|---|---:|
| 20 kΩ, 0.1%, RA0–3 | 4 | Vishay **MBA0204VD2002BC100** | 7.62 mm |
| 10 kΩ, 0.1%, RB0–3 | 4 | Vishay **MBA0204VD1002BC100** | 7.62 mm |
| 1 kΩ, RC0–3 and RK0–3 | 8 | Vishay **MRS16000C1001FCT00**, 1%, 0.4 W | 7.62 mm |
| 10 kΩ, RL0–3 and 5 V bleed | 5 | **MRS16000C1002FCT00** | 7.62 mm |
| 13 kΩ, RP0–2 | 3 | **MRS16000C1302FCT00** | 7.62 mm |
| 33 kΩ, RR0 | 1 | **MRS16000C3302FCT00** | 7.62 mm |
| 680 Ω, 3.3 V bleed | 1 | **MRS16000C6800FCT00** | 7.62 mm |
| 1 MΩ, RD0–3 | 4 | **MRS16000C1004FCT00** | 7.62 mm |
| 4.7 kΩ, R_SDA/R_SCL | 0 or 2 | **MRS16000C4701FCT00** | 7.62 mm |
| 100 Ω, RF0 | 1 | **MRS25000C1000FCT00**, 1%, 0.6 W | 10.16 mm |
| 330 Ω, RS0–2 | 3 | **MRS25000C3300FCT00**, 1%, 0.6 W | 10.16 mm |
| 1 kΩ, RE0/RT0–2 | 4 | Vishay **PR02000201001FR500**, 1%, 2 W, flameproof | 20.32 mm |
| 100 nF, CA0–3/C_U1/C_U2 | 6 | Kemet **C322C104K5R5TA**, X7R, 50 V | 5.08 mm |
| 1 µF, C_BULK | 1 | Kemet **C322C105K5R5TA**, X7R, 50 V | 5.08 mm |

MRS16 and MBA0204 bodies are at most 3.6 × Ø1.6 mm; MRS25 is at most
6.5 × Ø2.5 mm. The selected PR02 has at most 10 × Ø3.9 mm body and 12 mm
shoulder length. Keep the four power resistors at least 4 mm above the board,
with no heat-sensitive part or wire insulation touching their bodies. Bend leads
with pliers supporting the lead, not by pulling against the component body.

## Connectors and cable

- Carrier J1: **Harwin M20-9981546**, 15+15 male pins, 2.54 mm pitch, 3 mm
  solder tails. It stands on the component face. This replaces the earlier
  female stacking-socket suggestion for the cable-connected build.
- H4 cable: **Samtec IDSD-15-D-04.00**, 30-contact dual-row socket cable,
  nominal 4-inch length, or a verified pin-for-pin equivalent. Do not use a
  reversed/daisy-chain variant. Meter every occupied contact from H4 N to J1 N
  before power, with the cable disconnected from both boards: verify N→N for
  all 30 contacts and no shorts between different contacts. The P4 header is
  unkeyed. Mark pin 1 on both ends, seat both complete rows with no offset, and
  add strain relief after checking orientation. A stripe alone is not proof.
  These are marked bench connections, not a furnished reverse-proof keying system.
- Two-position board headers: **Harwin M20-9990246**; matching cable housings
  **M20-1060200** with loose contacts **M20-1180046** (22–30 AWG).
- J6 three-position board header: **M20-9990346**, housing **M20-1060300**,
  same crimp contacts. These basic connectors are **not polarized**: mark pin1,
  label each plug, and mechanically retain them. Never describe them as keyed.
- U1 connection header: **Harwin M20-9991046**, 1×10 2.54 mm male; mating
  housing **M20-1061000** with **M20-1180046** contacts. Pins are labelled in
  the build guide; a short individually checked harness goes to the module labels.
- Host 3.3 V: **4D gen4-Breakout** and **4DFFC-150**, the 30-way 0.5 mm Type B cable,
  wire pad20 directly to J5/1 and pad21 to J5/2. Verify those pads by continuity
  before power. The documented sockets are top-contact: exposed cable fingers
  face the contacts, with the blue stiffener toward the PCB. Check the actual
  socket contact side before closing its latch; do not infer seating from the stripe.

Use an open-barrel crimp tool (Harwin Z20-320 or a verified compatible tool)
for the cable contacts and tug-test each retained crimp. Label and retain J5
so it cannot be confused with a field-sensor plug.

Use insulated 28 AWG wire for short internal signals and insulated 26 AWG for short supply,
ground and clamp-return branches; the two continuous distribution spines use 24 AWG. Strip only the end needed for the joint. Solder wire
ends to the underside lead/pad joint; do not stuff multiple wires through a hole
already occupied by a component. Support the board on insulated spacers in an
enclosure; leave underside wire clearance and secure every cable against vibration.

## Primary drawings

- [4DFFC-150 cable and contact orientation](https://resources.4dsystems.com.au/faqs/hardware/gen4/)

- [Roth RE200-LF](https://www.roth-elektronik.com/product/RE200-LF)
- [Artekit pin strips](https://www.harwin.com/products/M20-9990446)
- [Proto Advantage machine pins](https://www.proto-advantage.com/store/datasheets/MPH100IMP40M-G-V-SM.pdf)
- [PA0005](https://www.proto-advantage.com/store/product_info.php?products_id=2200005)
- [IPC0142](https://www.chipquik.com/datasheets/IPC0142.pdf)
- [Artekit adapter](https://www.artekit.eu/resources/da-sot23-3-x2/doc/DA-SOT23-3-X2.pdf)
- [MRS resistors](https://www.vishay.com/docs/28724/mrs16m25.pdf)
- [MBA precision resistors](https://www.vishay.com/docs/28767/mbsmapre.pdf)
- [PR02 flameproof resistors](https://www.vishay.com/docs/28729/pr010203.pdf)
- [Kemet 100 nF](https://search.kemet.com/download/specsheet/C322C104K5R5TA)
- [Kemet 1 µF](https://yageogroup.com/download/specsheet/C322C105K5R5TA)
- [J1 header](https://www.harwin.com/products/M20-9981546)
- [H4 cable](https://www.samtec.com/products/idsd-15-d-04.00)
- [Two-pin header](https://www.harwin.com/products/M20-9990246),
  [housing](https://www.harwin.com/products/M20-1060200),
  [crimp contact](https://www.harwin.com/products/M20-1180046)

These are selected part numbers and dimensional evidence, not an assertion of
current distributor stock or a completed physical fit test.
