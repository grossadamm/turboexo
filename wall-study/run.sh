set -eu
D=$HOME/Documents/TurboExo-work-2026-12-18
export OPENBLAS_NUM_THREADS=1
NODE_PATH=$D/node_modules $D/node_modules/.bin/esbuild view.js --bundle --minify --outfile=/tmp/wall.js
"$D/.venv/bin/python" build.py > results.txt
