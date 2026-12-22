set -e
node_modules/.bin/esbuild assembly11/app.js --bundle --minify --outfile=assembly11/bundle.js
.venv/bin/python - <<'PY'
from pathlib import Path
import json
r=Path('assembly11');root=Path.home()/'Documents/TurboExo scans 2026-12-18'
paths=json.loads((root/'Exhaust study 05/Paths.json').read_text())
paths[7].append([298.67,242.61,-394.58])
s=(r/'view.html').read_text().replace('APPJS',(r/'bundle.js').read_text().replace('EXO_PALETTE11',(r/'colors.json').read_text()).replace('EXO_PATHS11',json.dumps(paths))).replace('GLBDATA',(r/'data').read_text())
(root/'Hot side 11/Inspect.html').write_text(s)
Path('show11.html').write_text(s.replace('100vh','650px'))
PY
