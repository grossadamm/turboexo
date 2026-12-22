# Arctic cluster previews

These desktop studies use the [cluster simulator](../../firmware/cluster/README.md)
for the original frames, telemetry, labels and tick marks. Each mode keeps a
black background with a short glow around illuminated graphics.

- Street uses a curved tachometer and displays oil pressure, coolant, fuel and boost.
- Track carries the same RPM gradient along its rising ribbon. Oil temperature
  replaces fuel and the coolant scale spans 120–240°F. The tach glow fades over
  about 12 pixels, reaching 16 near the tip. Bar glows extend about 8 pixels.
- Tuning shows the last eight seconds of RPM, MAP and throttle. Cyan, mint and
  amber lines brighten toward their newest recorded points. The history keeps
  the source timestamps, including multiple samples at the same time.

The preview target defines `CLUSTER_DESIGN_REFERENCE` to preserve its original
comparison frames. The device and normal simulator use the native Arctic
renderer in [the firmware UI](../../firmware/cluster/README.md#arctic-display).
The desktop compositing and video tools stay on the host.

## Render

Use a little-endian Mac or Linux host with CMake, a C++17 compiler, FFmpeg with
libx264, and `LVGL_SOURCE_DIR` pointing to LVGL 9.5.0. From the repository root,
run one of the following commands.

```sh
dashboard/street-arctic/render.sh
dashboard/street-arctic/render.sh work/arctic-modes track
dashboard/street-arctic/render.sh work/arctic-modes tuning
dashboard/street-arctic/render.sh work/arctic-modes all
```

The first argument selects the build and output directory. The second selects
the mode. Defaults are `work/street-arctic-tight` and `street`. Each run tests
the effects before writing the selected 1280 × 800 stills and 60 fps videos.

| Mode | Still | Video |
| --- | --- | --- |
| Street | `Arctic.png` | `Street-Arctic.mp4` |
| Track | `Track-Arctic.png` | `Track-Arctic.mp4` |
| Tuning | `Tuning-Arctic.png` | `Tuning-Arctic.mp4` |

Each 28-second video opens on the current simulator display and crossfades to
Arctic at the same 6,890 RPM sample. At 4 seconds a staged display test sweeps
the tachometer or reveals the first replay window. The [replay](../esp32p4-mocks/README.md)
begins at 6.25 seconds with recorded engine data. Speed, fuel level and oil
temperature are simulated. Oil pressure and raw AFR are unverified. The oil
warning at 24.75 seconds is a staged visual overlay. Colors are illustrative.
The studies run independently of the device firmware and accepted mocks.
