# Arctic Street preview

This is a desktop rendering study for the 1280 × 800 Street display. It uses the
[cluster simulator](../../firmware/cluster/README.md) for the original frame,
telemetry, labels and tick marks. The Arctic layer replaces the Street arc and
bar fills. Its background is black, with light fading out over approximately
12 pixels beyond the arc, 16 near the moving tip and 8 around the bars.

Run `dashboard/street-arctic/render.sh` from the repository root on a little-endian
Mac or Linux host with CMake, a C++17 compiler, FFmpeg with libx264, and
`LVGL_SOURCE_DIR` pointing to LVGL 9.5.0. The script runs the glow tests and
writes `Arctic.png` and `Street-Arctic.mp4` under `work/street-arctic-tight/`.
Pass another output directory as the first argument to keep a separate build.

The 28-second video opens on the current Street display and crossfades to
Arctic at the same 6,890 RPM sample. The sweep at 4 seconds and the oil alert
at 24.75 seconds are staged. The intervening [replay](../esp32p4-mocks/README.md)
uses recorded engine data with simulated speed and fuel. Colors are illustrative.
This preview runs independently of the device firmware and accepted mocks.
