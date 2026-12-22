# Rev D2 connection update — independent pin check and regression checks

The user rejected the ribbon interface. Rev D2 uses the existing labelled
**3V3 OUTPUT solder pad** and the **H4 male header**. The gen4-Breakout and
4DFFC-150 are removed from the active shopping list and connection instructions.

## What changed

Only the host connection and its documentation:

- P1.3V3 → labelled3V3 OUTPUT pad.
- P1.GND → H4/3 GND.
- P1.SDA → H4/25 GPIO15; P1.SCL → H4/26 GPIO16.
- P1.MODE → H4/21 GPIO19; P1.SPARE → H4/20 GPIO26.
- P1.NC remains unconnected. No H4 5 V connection.

An independent read-only pin check verified the five H4 assignments against the
manufacturer's table and the output pad against its official rear-layout image.
That image labels the upper pad of the upper-right pair3V3 OUTPUT and the lower
pad GND. The actual purchased board must be identified by its silkscreen and
measured before attaching the carrier. FFC pin numbers must not be reused on H4.

## What did not change

The carrier component set, fitted/optional status, component pin-to-net mapping,
hole coordinates, body keepouts, internal jumper list and electrical calculations
are unchanged from the reviewed D1 build. P1's description and the external-host
metadata now identify the direct pad/header route. The generator continues to
check all four optional pull-up populations:43/45/45/47 internal jumpers plus
two continuous buses,94 mapped pads, minimum modeled body gap1.08 mm.

Fuel J2/2 and oil J3/2 remain NC. Brake J4/2 remains current-limited through R15.
The same shared vehicle-ground plan applies through the H4 ground lead rather
than a ribbon-ground conductor. The existing approximate16 mA carrier load and
narrow positive-fault calculations are not newly measured by this connection change.

## Assembly and use status

The specified bench carrier remains ready to solder after normal part/orientation
dry-fit. Use [CONNECTIONS.md](CONNECTIONS.md) for the six leads. Verify the actual
3.3 V pad while the carrier is detached, remove all power before soldering, and
strain-relieve the pad lead. Removable carrier-end connections permit all six
host wires to be disconnected for standalone bench tests without unsoldering the
P4 pad. USB unplugged alone does not isolate that soldered output lead.

Current-limit bench tests, actual ground-path/voltage-drop checks, firmware changes
and installed sensor calibration still precede vehicle use. A common ground is
not a guarantee of negligible USB return drop, and no new chassis bond is added
through the carrier. Negative faults, load dump and broader vehicle-fault paths
remain outside the stated positive0..+16 V carrier-branch model.

Earlier electrical and assembly reviews are retained in
[the D1 archive](archive/revD1/REVIEW.md). Those historical FFC connection references
are superseded by the current map; their carrier-circuit findings remain applicable.

Sources: [4D H4 table and output-pad specification](https://resources.4dsystems.com.au/datasheets/esp32p4/esp32-p4-series/),
[official labelled rear layout](https://resources.4dsystems.com.au/datasheets/esp32p4/img/ESP32-P4-Layout.webp).
