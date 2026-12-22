# TurboExo elbow hardware

Open Inspect.html offline. Hardware.glb contains only the five new envelopes in Hot side 11 coordinates (vehicle X, Z, −Y in metres). The viewer adds four context meshes from Hot side 11 and 270,822 original engine scan samples. This is a separate study. No master or tune changes.

The original vertical crop mixed the weld, shoulder and sidewall. A tilted crop isolates 3,778 wall samples. The central 98% span about 137 degrees around the axis. Separate lower and upper fits give 25.85 and 25.83 mm OD. The joint fit gives 25.84 mm OD with median and 90th percentile absolute radial residuals of 0.025 and 0.072 mm. These describe surface fit only.

Vehicle millimetres, X forward, Y driver, Z up. The bung axis passes through (384.262, 330.357, −149.703) along (−0.23955, 0.27731, 0.93044). The modeled barrel spans −5 to +6 mm along that axis. The shoulder to +8.8 mm and hex to +16 mm simplify edge rounding and omit the weld. Three flats have substantial side samples. A regular hex fit gives 18.66 mm across flats, with 18.71 and 18.61 mm in separate halves. Opposite flats remain inferred.

The O₂ and stud spans use the prior measure.py fits. Their caps mark sampling limits. All meshes close unseen surfaces for display. IMG_3074, 3075 and 3081 support identification only. No thread sizes, tool sizes or fabrication tolerances established.

## Rebuild on Fleet

Run from this folder with the transferred snapshot installed.

    D=$HOME/Documents/TurboExo-work-2026-12-18
    NODE_PATH=$D/node_modules $D/node_modules/.bin/esbuild view.js --bundle --minify --outfile=/tmp/exhaust-view.js
    $D/.venv/bin/python recover.py
