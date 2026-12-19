set -eu
D=$HOME/Documents/TurboExo-work-2026-12-18
export OPENBLAS_NUM_THREADS=1
NODE_PATH=$D/node_modules $D/node_modules/.bin/esbuild view.js --bundle --minify --outfile=/tmp/flex-wall.js
"$D/.venv/bin/python" assemble.py
