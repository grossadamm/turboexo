#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
out="${1:-$here/../../work/street-arctic-tight}"
: "${LVGL_SOURCE_DIR:=${TURBOEXO_DEPS:-$HOME/TunerStudioProjects/TurboExo-deps}/lvgl-9.5.0}"
cmake -S "$here" -B "$out/build" -DCMAKE_BUILD_TYPE=Release -DLVGL_SOURCE_DIR="$LVGL_SOURCE_DIR"
cmake --build "$out/build" --target street_arctic street_effects_test --parallel 6
(cd "$out/build" && ctest -R '^street_glow$' --output-on-failure)

"$out/build/street_arctic" | ffmpeg -nostdin -y -loglevel error \
    -f rawvideo -pix_fmt bgr0 -s 1280x800 -r 60 -i - \
    -vf 'scale=out_color_matrix=bt709,format=yuv420p' -c:v libx264 -crf 15 -preset fast \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart \
    "$out/Street-Arctic.mp4" \
    -vf 'select=eq(n\,140)' -frames:v 1 -update 1 "$out/Arctic.png"
