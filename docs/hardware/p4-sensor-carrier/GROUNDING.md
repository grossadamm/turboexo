# SG2 — explicit shared-ground installation for Rev E

**The board is approved to solder as the specified bench prototype.** Use the direct pad/H4 interface in [CONNECTIONS.md](CONNECTIONS.md).
This plan defines the external ground connection; the external power-ground scheme is unchanged. The component holes and local
connections now follow Rev E, while resistor values and electrical nets stay the same.

## Wire the common reference this way

Use a regulated **non-isolated vehicle 12 V-to-5 V USB-C supply** whose vehicle
input negative and USB output electrical GND are common. Connect its negative
input to the existing vehicle ground network/bond used by the sender. Keep that
connection clean, mechanically secure and sized for the display supply current.
Follow the supply manufacturer's input wiring/fusing requirements; this carrier
is not a 12 V supply conditioner.

| Ground connection | Specified route |
|---|---|
| Sender return | Keep its existing vehicle-ground connection |
| USB supply input negative | Vehicle common ground network |
| USB supply output GND | Common with input negative by the selected non-isolated supply |
| P4 ground | USB-C cable's **electrical GND**, not an assumed connector-shell bond |
| Carrier ground | P4 → H4 pin3 → P1.GND → carrier ground bus |
| ADS1115 ground | Carrier ground bus → U1.GND/module GND |

The sender and ADC therefore share a deliberately connected reference through
the vehicle power-ground system. In the optimized layout P1.GND is at C20R6 and U1.GND at C26R3;
the existing ground-bus wire list already makes their connection.

**Do not add a second fuel-return wire to the carrier.** Only sender signal goes
to J2/1; J2/2 stays NC. J3/2 also remains NC. J4/2 reaches the bus only through
R15, 2.20 kΩ—never bypass it with a ground jumper.

Keep pump, starter, alternator and other heavy-load returns on their existing,
adequately sized vehicle power-ground paths. They must not use the carrier,
sensor-interface lead, or USB cable as return wiring. Locate the display-supply ground connection
so heavy-load current does not share a thin sensing/branch conductor.

This is an installation requirement, not a statement that a particular USB
adapter has already been checked. An isolated converter, floating power bank,
or unspecified computer USB source does not automatically meet this plan.
Use the specified vehicle supply for installed operation rather than improvising
an extra ground bond through a signal connector.

For USB-C power, the 4D module's H3 selects the centre/right position in the
manufacturer's orientation. Its two USB-C ports share VBUS: do not attach two
independent powered USB sources simultaneously. Preserve the existing programming
and power arrangement until the selected supply wiring is verified.

## Preserve the intended return path

The ordinary display supply current must return through its USB power cable,
not through the H4-to-carrier ground lead. Use electrically floating button contacts: neither J11/2 nor
J12/2 may be tied to the chassis by a button body, illuminated-switch common or
metal mount. Insulate the carrier and ADC mounting from chassis. A metal button
body is acceptable only if its contacts are electrically isolated from it.

With ALL power removed, temporarily disconnect the intended converter USB cable
and measure carrier-GND-to-chassis resistance with the other intended accessories
connected. Check buttons in both states. There should be no second unexplained
low-resistance bond. Known sensor paths are kilo-ohm-scale and must be distinguished
from a near-short; let capacitors settle. Include any ECU interface, USB debug
connection, cable shield and mounting hardware in this audit. Identify an unexpected
bond and review its current path before power; do not blindly remove a required
interface ground or assume the sensor-interface ground lead is an acceptable alternate power return.

For normal installed shutdown, switch/fuse the converter's **positive input** as
specified for the supply and preserve its negative bond and USB cable connection.
Verify that input negative and USB electrical ground remain common with the
converter off/disabled. Low-side switching or unplugging the only power cable can
remove the reference assumed by the off-state fault calculation. For servicing or
changing to computer USB power, disconnect the vehicle signal harness first.

The purchased model is the ESP32-P4-70 non-touch. 4D gives **865 mA typical at5 V**
under simple display conditions, not a maximum. The converter and cable need
startup/display/peripheral-current margin and must keep module voltage within the
manufacturer's4–6 V range. A5 V/2 A supply/cable capability is a practical initial
sizing allowance, not a verified peak-load specification; test the actual build.
A sufficient current rating does not guarantee a low enough ground voltage drop.

## Checks by stage

**Before soldering:** dry-fit the actual parts, establish component/solder-side
orientation and confirm the resistor/diode markings. No new sender-specification
research or ground-offset measurement is required to place and solder the parts.

**After soldering, unpowered:** verify ground-bus continuity, rail separation,
J2/2 and J3/2 NC, and approximately2.2 kΩ from J4/2 to carrier GND with the field
harness disconnected. Confirm diode directions and every listed jumper.

**First power:** use the standalone current-limited 3.3 V bench arrangement in
the electrical guide, with P4 and vehicle disconnected. Then test the board and
module before moving to the installed power setup. Never combine the standalone
bench supply and host power feeds.

**Installed commissioning:** with all power removed, confirm the complete ground
path from sender ground through the intended vehicle/supply network to the actual
P4/carrier/ADC ground points. Do not use the USB shell as a substitute for electrical
GND or use an ohmmeter on powered wiring. Then, using the intended vehicle supply
and with fuel signal disconnected, measure DC millivolts from sender return to
carrier GND during pump operation, changes in display load, and cranking.

### Numerical fuel commissioning check

Define the signed measurement as **sender ground minus carrier/ADC ground**:
red meter probe on the sender-side ground, black on carrier ground. With a
nominal2.6 V after D1 and the factory full-float low endpoint6.4 Ω:

`Vfuel(relative to carrier GND) ≈ (2.6×6.4 + 1000×ground_offset)/(1000+6.4)`

At zero offset this is about16.5 mV before attenuation. At approximately−16.6 mV
ground offset it reaches zero. That is only about19 mΩ total return resistance
at the display's865 mA typical load. This is an illustration of sensitivity, not
an allowable-return-resistance specification; diode drop, load and temperatures vary.
A sender-ground rise of+10 mV adds roughly19 ADC counts and can make fuel appear
lower; a display-ground rise makes the signed offset negative and can make fuel
appear higher or clip the full-end reading. Ground continuity alone is insufficient.

For normal-input commissioning (NOT a fault test), power off before connecting a
measured approximately6.4 Ω substitute between the **actual harness fuel signal
and the actual sender-side ground**. Isolate only the sender's signal as necessary;
leave the pump wiring and intended ground path intact. Do not put the substitute
across carrier J2/1 and unused J2/2. Record actual raw A0 and the signed ground
voltage through display-brightness/load changes, pump operation and cranking.
Also verify half/empty substitutes before accepting a full range calibration.
Remove all substitutes and real sensors before any positive-fault testing.

Acceptance requires actual A0 to remain above its local ADC ground with margin
against measured noise/offset, no clipping or below-ground operation, and
load-dependent indicated error within the chosen fuel-gauge tolerance. Set that
accuracy target explicitly during commissioning; the factory float-resistance
points are not a complete liters curve. Do not hide a failed endpoint/load test
with software clamping or a misleading calibration.

If USB return drop fails this check, correct the power/reference arrangement
before installed use. The module also provides a documented regulated5 V H1
terminal input with H3 centre/left, which can support a shorter adequately sized
return. That is an alternative to evaluate, not an automatic switch in this plan
or a guarantee that H1 fixes all ground offsets. No such switch was performed.
Soldering the carrier does not establish vehicle calibration, firmware function
or fault qualification. The current carrier layout can be assembled and tested
while those installation measurements remain outstanding.

## Source and verification

[4D module documentation](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/)
identifies H4 pins3/4 as ground, the upper-right3V3 OUTPUT solder pad, and the
USB power selector/shared-VBUS behavior. See [CONNECTIONS.md](CONNECTIONS.md)
for the exact six-wire mapping and physical identification. The shared-ground converter arrangement is a design
requirement for this installation; it is not supplied by that module datasheet.
The actual converter, ground-bond resistance and powered behavior remain unmeasured.
