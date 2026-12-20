# TurboExo · Master assembly 30

Preserved 19 December 2026 from the 18 December scan project. Git tag `turboexo-master30-20261218`.

## Open the viewer directly

[Download Inspect.html](Inspect.html) and open it locally in a browser. In a Git LFS checkout of main, open the file directly from this folder. If you see a small text pointer, run `git lfs pull --include="docs/scans/2026-12-18/master30/Inspect.html"` from the repository root.

The standalone viewer matches the archived copy byte for byte. For linked reports, separate model exports or the original release tag, extract the full archive below.

## Restore the viewer

On the laptop the working viewer is in `~/Documents/TurboExo scans 2026-12-18/Master assembly 30/Inspect.html`. Keep the original project intact. For recovery, use this directory from the tagged checkout with Git LFS objects present, or the standalone `release` directory on claude-fleet under `~/Documents/TurboExo-archive-2026-12-18-M30`. The Fleet copy has real files and needs no Git server.

From this directory, with Python 3 and a fresh destination, run

```sh
python3 verify.py
dest="$(mktemp -d "$HOME/TurboExo-restored.XXXXXXXX")"
python3 -m zipfile -e "data/Master assembly 30.zip" "$dest"
open "$dest/Master assembly 30/Inspect.html"
```

The last command is for macOS. Elsewhere open the extracted HTML locally. Keep its sibling files together. Try **Radiator corner** and **Fuse box**, then switch between **Parts** and **Points**. Reset returns to the full car. The gauge holder, Rev 13B intake and inferred frame extensions start visible. The body is optional. The archive preserves the saved viewer defaults, not transient camera positions.

## What to recover

- `data/Master assembly 30.zip` contains the interactive view, models, register, source files and evidence reports. `Visible.glb` is the default export. `With body.glb` includes the exterior. Use `Compact.glb` to exclude the gauge and intake designs. These are alternative assemblies.
- `data/Aligned points.ply` preserves four registered point clouds. `Vehicle.ply` is the derived mesh. The installed nose has its own points, surface and registration under `data/Body scan 01`. Preserve scanner millimetres and use the registration records before comparing to viewer geometry in metres. Scans govern dimensions. Estimated geometry and proposed parts remain distinct from physical fit evidence.
- `data.sha256` checks the ten release files. `SHA256SUMS` checks the archive contents. `Layers.json` and `Register.csv` are also readable without extraction.
- The six original scanner project folders and global marker library are stored separately on Fleet in `../Projects` relative to `release`. Check them with `python3 verify.py --projects ../Projects`. Work from a duplicate when opening in RevoScan because the application can update caches.
- The Git bundle stores history. LFS payloads are separate. See the preservation receipt alongside the bundle. The snapshot covers this release and its scan inputs. Older working directories and installed build environments are outside its scope.
