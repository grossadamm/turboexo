# Rev D1 grounded-sender correction — 2026-11-20

## Two fresh independent reviews of SG1 and the build

At the user's request, two other agents independently reviewed the current
shared-ground electrical plan and complete soldering package, without treating
earlier approvals as evidence. Both concluded that the board can be soldered as
a **standalone bench prototype after normal dry fit**. They found no new carrier
netlist, diode-orientation, hole-map or jumper-table error requiring a circuit change.

They independently reproduced the94 pad coordinates/mirroring and all current
pull-up configurations, exact part ratings/geometry, and the conservative limits:
0.2462 V ADC,0.2156 V settled off rail, R15 about7.424 mA/0.11879 W. R14's
125°C resistance-corner dissipation is0.03714 W; the previous0.03675 W figure is
now labelled initial-tolerance-only.

The reviews found installation and instruction gaps, now corrected:

1. **Fuel accuracy needs a numerical endpoint/load check.** The nominal factory
   full low endpoint6.4 Ω produces only16.5 mV before attenuation. About16.6 mV
   of display-ground rise can erase it even though grounds are connected. SG1 now
   specifies signed voltage measurement and a measured full-endpoint substitute
   at the actual harness/sender ground, with pump wiring preserved. A0 must retain
   positive operating headroom and meet the chosen load-dependent gauge error
   budget. USB compliance/continuity alone is not an accuracy result.
2. **Prevent a second power-return path through the carrier.** Button contacts and
   carrier/ADC mounting must be isolated from chassis; inspect debug and ECU links.
   The unpowered test temporarily removes the intended USB return and looks for
   another unexplained low-resistance bond with accessories/buttons in their
   intended states. The normal display current belongs in the USB power return,
   not FFC21. This is now explicit rather than implied by “shared ground.”
3. **Installed shutdown preserves ground.** Switch the converter's positive input,
   preserve its negative and USB ground paths, and verify off-state continuity.
   For power-source changes/service, disconnect the vehicle signal harness first.
4. **Power capacity is not established by the connector name.** The known non-touch
   P4-70 has865 mA typical draw in the maker's simple test, not a maximum. The
   supply/cable need load/startup margin and voltage verification. USB-C remains
   the requested plan; H1 is described only as an alternative if measurements fail.
5. **Artwork population was ambiguous.** Dots now mean mapped holes; NC/DNP holes
   are hollow and optional/DNP footprints dashed. R9/R10 are labelled optional.
   The component coordinates and circuit remain unchanged. Bench substitute
   connections are explicit so unused J2/2 is not mistaken for a ground terminal.

No actual hardware or vehicle testing was performed. The approved soldering scope
has not been expanded into an installed-use or accurate-fuel-gauge guarantee.
The detailed procedures are in [GROUNDING.md](GROUNDING.md).


## SG1 shared-ground installation update

At the user's explicit request, shared ground is now a defined external wiring
requirement in [GROUNDING.md](GROUNDING.md), not an unresolved prerequisite to
soldering. Select a regulated non-isolated vehicle-to-5 V USB-C supply with input
negative and output electrical ground common. Its negative joins the sender's
existing vehicle ground network. USB electrical GND, P4 GND, FFC21/P1.GND and
ADS1115 ground complete the common reference. Heavy-load power returns remain
separate, J2/2 and J3/2 stay NC, and the brake return remains through R15.

A separate independent reviewer checked that this plan preserves the reviewed
return paths and permits bench soldering with ordinary part-fit/orientation
checks. The main agent verified the external ground graph and byte-equivalent
component, pad, box, wire, tap and calculation data before/after the update.
No PCB component or jumper change was needed; all four population checks pass.

**Soldering status: ready for the specified bench assembly.** Post-solder
continuity and current-limited tests still precede installed use. The actual USB
supply, ground voltage drop, calibration and vehicle behavior are not declared
verified. A shared net is not a guarantee of equal voltage at every point; that
is checked during commissioning, not by asking the user to re-characterize the
known Miata sender before soldering.


## Evidence and change

The user explicitly confirmed that the fuel sender ground is grounded. This closes
the earlier question about whether to create a dedicated carrier return. Rev D1
keeps the sender's existing vehicle return and makes **J2/2 NC**, with no jumper
or cable wire. It does not establish the exact ground-bond location, resistance,
or the P4 supply's ground reference; those still require measurement.

The brake carrier return is now **J4/2 → R15 2.20 kΩ → GND**. Its harness ground
state was not inferred from the fuel answer. R15 limits this carrier branch even
if an external switch return also has a chassis bond. J3/2 remains NC for the
body-grounded oil sender. No new IC, adapter or large circuit was introduced.

## Independent verification

A new independent read-only reviewer checked the modified circuit and emitted
artifacts against primary component data and the confirmed fuel-ground fact:

- J2/2 and J3/2 have no wire edges in every optional pull-up population.
- J4/2 reaches R15/1 only; there is no direct wire path to GND bypassing R15.
- R15/2 reaches the carrier/host ground spine. A0 and A2 divider networks remain intact.
- All94 pad identities and mirrored coordinates agree. Base43 internal jumpers,
  or45/45/47 with optional pull-ups; modeled minimum keepout gap1.08 mm.
- R15 minimum at the conservative1%/100 ppm/°C/125°C film-temperature corner:
  `2200 × 0.99 × (1 − 100e−6 × 105) = 2155.131 Ω`.
- At16 V, carrier return current ≤7.43 mA and resistor power ≤0.119 W.
  Vishay MRS16000C2201FCT00 provides0.4 W P70, ±1%, ±50 ppm/K, subject to
  its stated mounting/film-temperature conditions. Substitutions need local derating.
- The existing ADC maxima remain0.246197 V and settled fault-derived rail bound
  0.215550 V with the conservative generic resistor-temperature model. Those
  numbers use20°C resistor reference and include a possible future third bias diode.

Main-agent generation/graph checks and a separate focused return-path audit pass.
No physical construction or measurement was performed by the assistant.

## Limits and remaining measurements

This removes the *added low-resistance carrier return path*, not every external
fault current. A+16 V fault on a7 Ω chassis-grounded sender can still drive about
2.3 A through the vehicle's sender/ground circuit before source/harness limits.
A chassis-bonded closed brake switch can similarly carry external fault current.
The7.43 mA bound applies only to R15's carrier branch. Negative faults, ground loss,
external chassis disturbances and load dump remain outside the scope.

Confirm the actual P4 power-ground topology; USB-C does not prove a vehicle-ground
reference. Measure sender-return-to-carrier-GND during pump/crank/display load.
A10 mV reference shift adds about18 ADC counts, against a nominal full-tank34 counts.
Enough negative offset can clip single-ended A0. Calibration cannot reliably remove
load-dependent offset; the measurement interface may need adjustment if it is large.

At a nominal post-diode excitation of2.85 V, an isolated brake switch gives about
7.34 mV closed /37.70 mV open. Its nominal current is about0.235 mA. A chassis-bonded
closed contact can read near zero instead. Test actual contacts and reference offset;
15/25 mV hysteresis is only an initial bench candidate, not a qualified threshold.
Open/broken wiring still resembles normal open switch. Preserve independent warning
where present and do not connect a powered OEM lamp feed to this input.

Test the standalone divider inputs with actual sensors removed. Test R15 separately
through J4/2, or through an isolated J4/1–J4/2 jumper, never by grounding J4/2 directly.
The corrected documentation distinguishes total source current from the R15-only
branch current. Existing firmware still needs A2 handling and gain/calibration changes.

Sources: [Vishay MRS16](https://www.vishay.com/docs/28724/mrs16m25.pdf),
[TI ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf),
[4D module](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/).
Previous review findings and rejected direct returns are preserved in `archive/revD/`.
