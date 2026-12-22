# Rev C — what to reuse and buy

**Use this list. The old Rev B list is archived and superseded.**

## Reuse from the old setup

- The **ADS1115 module** and its removable socket.
- Old **R1, 1 kΩ**, for the new fuel bias R1.
- Old **R5, 10 kΩ**, for the new brake pull-up R7 (R7 is a NEW designator).
- Up to **five old two-pin headers/plugs** for fuel, oil, brake, mode and spare.
  The old board documented seven. Recover only undamaged parts and relabel by function.
- Suitable hookup wire, blank perfboard if already available, and mounting spacers.
- Old **R9, 4.7 kΩ**, can fill one optional I²C pull-up position if needed.

Measure recovered resistors. 5% tolerance and ≥¼ W are adequate here; the new
layout uses 10.16 mm lead spacing and allows bodies up to6.5 ×3 mm. Old clipped
leads must still reach. Do not carry old J numbers or wake-circuit wiring across.

## Buy only what is missing

| Quantity | Item |
|---:|---|
| 1 | Small isolated-pad perfboard: at least24 ×18 usable holes, 2.54 mm pitch; about70 ×50 mm is convenient |
| 5 | Additional **1 kΩ, ≥¼ W** axial resistors, assuming old R1 is reusable; six fitted total |
| 0 or 1 | **10 kΩ, ≥¼ W**, only if old R5 cannot be reused |
| 3 | **100 nF ceramic capacitors, ≥10 V**, preferably X7R; 5.08 mm lead spacing, body≤6 ×4 mm |
| 2 | Normally-open momentary buttons for mode and spare, if not already owned |
| 1 | **gen4-Breakout**, only if not supplied with the P4 |
| 1 | **4DFFC-150** 30-way0.5 mm Type B cable, only if not already owned |
| As needed | Short insulated hookup wire and a few header pins/plugs; P1/U1 can be wired directly to their solder pads |

There are **no chip adapters or new ICs**. The old wake optocoupler, 220 µF
capacitor, wake diode/resistors, Pi GPIO header, UPS and wake-button wiring are
not carried into this circuit. No separate3.3 V regulator is needed: power comes
from the host's documented3.3 V output.

Leave oil bias R8 empty. Leave R9/R10 empty until the ADC's actual I²C pull-ups
are checked. Spare analog/digital inputs have no extra components now.

All resistor connections are ordinary axial lead soldering. Capacitors are
nonpolar. Use insulated wire for crossings and keep the finished board supported
above its soldered wire ends. Mark every plug; reused basic headers are not keyed.

[gen4-Breakout](https://resources.4dsystems.com.au/datasheets/accessories/gen4-Breakout/)
· [4D cable specification](https://resources.4dsystems.com.au/faqs/hardware/gen4/)
