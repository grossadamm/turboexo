#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
out="${1:-$here/../../work/street-arctic-tight}"
case "${2:-street}" in
    street|track|tuning) modes=("${2:-street}") ;;
    all) modes=(street track tuning) ;;
    *) echo "Usage: $0 [output-directory] [street|track|tuning|all]" >&2; exit 2 ;;
esac

: "${LVGL_SOURCE_DIR:=${TURBOEXO_DEPS:-$HOME/TunerStudioProjects/TurboExo-deps}/lvgl-9.5.0}"
cmake -S "$here" -B "$out/build" -DCMAKE_BUILD_TYPE=Release -DLVGL_SOURCE_DIR="$LVGL_SOURCE_DIR"
cmake --build "$out/build" --target street_arctic street_effects_test --parallel 6
(cd "$out/build" && ctest -R '^street_glow$' --output-on-failure)

for mode in "${modes[@]}"; do
    case "$mode" in
        street) title=Street; still=Arctic ;;
        track) title=Track; still=Track-Arctic ;;
        tuning) title=Tuning; still=Tuning-Arctic ;;
    esac
    "$out/build/street_arctic" "$mode" | ffmpeg -nostdin -y -loglevel error \
        -f rawvideo -pix_fmt bgr0 -s 1280x800 -r 60 -i - \
        -vf 'scale=out_color_matrix=bt709,format=yuv420p' -c:v libx264 -crf 15 -preset fast \
        -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart \
        "$out/$title-Arctic.mp4" \
        -vf 'select=eq(n\,140)' -frames:v 1 -update 1 "$out/$still.png"
done
