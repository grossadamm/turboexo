# Current bench build — 2026-11-23

**Latest user confirmation (2026-11-23): full board soldered.** The actual board is reported as 18 × 24 holes (01–18 / A–X), identified as the common 50 × 70 mm perfboard. The generated Rev E2 drawing uses 30 × 22 holes, so its physical coordinates must not be assumed to match this assembled board. Electrical net names remain the reference; actual placement and continuity are not independently verified. No powered test is confirmed.

User requested correction of the missing ESP32-P4 carrier header. Active layout
is **Rev E2**: P1 is a straight 1×7 header at **C29R12–C29R18** with a removable
harness. Top-to-bottom pins: 3V3, GND, SDA, SCL, NC, MODE, SPARE.

The already-soldered female ADC socket remains **C26R2–C26R11**. All other
component hole positions are retained. The generated diagram remains 30 × 22 holes;
no larger board or ADC harness is required by this revision.

Historical construction checkpoint (superseded by full-board completion above): fit D1, R1, R2,
R11 in row 8 and form B01, B02, B04; retain tails for subsequent joins and rails.
These positions remain valid. Use the Rev E2 assembly guide for subsequent
P1 work; the scattered P1 pads and their former connections are superseded.

Actual solder joints, ADC module fit, P1 mating-connector fit and powered
operation remain unverified. No power-up or vehicle verification is reported.

The former Rev E build is archived under `archive/revE-scattered-P1/`.
`reference/rev-e-original-routes.json` records historical routes, not the current
P1 design. Current checks preserve the ADC socket and verify the revised layout.

R9 and R10 are confirmed installed by the user. Preserve them at the existing locations. Both pull-ups and their W12/W5 connections are included in the default diagram.

2026-11-23: User requested oil excitation populated. R8 selected provisionally as 2.20 kΩ, 1%, ≥¼ W; D3 is 1N4148-TAP, band toward R8. Diagram includes B07/B08. Actual installation and temperature accuracy are unverified. At 3.3 V, ignoring diode drop, excitation current is bounded by 1.5 mA and resistor dissipation by 4.95 mW for a grounded signal. The sender curve remains unknown; firmware temperature conversion requires calibration.

Next bench step: disconnect all power and external harnesses; check supply resistance, intended net continuity and unintended bridges before power-up. Oil sender calibration and firmware support remain unverified despite completed soldering.
