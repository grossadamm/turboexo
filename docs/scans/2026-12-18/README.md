# TurboExo scan record • 18 December 2026

**Current release** — [Master assembly 30 and recovery instructions](master30/README.md)

## Historical Master 15 notes

The local dataset is in `~/Documents/TurboExo scans 2026-12-18`. Open `Master assembly 15/Inspect.html` and choose **Wall** to isolate the six additions. **Footwell** shows the earlier reconstruction. **Body** isolates the separately registered installed nose. The WRX viewer had the same embedded geometry when checked.

## What is preserved

- [File inventory](inventory.tsv) records relative path, bytes and SHA-256 for 2,034 files totaling 11,258,057,392 bytes. It covers the scan folder at capture, including studies, available build scripts, source data and exports. It excludes dependency directories, symbolic links, caches and the local Scan records folder. It does not index original Revo projects elsewhere or files in other worktrees.
- [Layer catalogue](layers.json) is the Master 15 snapshot. Its 121 entries plus VehicleScan make 122 mesh nodes in the interactive viewer. The main GLB contains 90 mesh nodes. The portable reconstruction GLB contains 88. The interactive viewer also carries hypotheses, alternate layouts and inspection crops.
- [Geometry verification](geometry.tsv) records 44 comparisons with the source meshes. Every compared face index matched. The maximum vertex export difference was 0.0000724 mm after coordinate conversion. This tests file fidelity only. The body scan and vehicle scan are separate observations. See their registration reports before assessing fit.
- [Accelerator measurements](accelerator.tsv) preserve the 12 candidate rim measurements. Two are irregular. Depth and through-holes are unverified. See `Footwell study 15/source/pad15/README.md` for coordinate conventions.
- The large files remain in Documents. This record detects file changes or loss but cannot restore the raw scans by itself. The local replay is on the same disk.

## Geometry included

Study 11 contributes 515,097 faces including the sheet's inferred region. Study 15 adds 80,021 faces for 595,118 total, excluding the hypothetical fourth heel bore and optional panel infill. The six new layers are the outboard panel, round member, diagonal, raised detail, stem and angled surface. The round member fits a 44.73 mm outside diameter over a partial arc. Its ends and hidden side remain unknown. Assumed sheet thickness and invented attachments are excluded.

The 15,028-face WallPanelinfill is available in the viewer only among the three products checked. HeelInferred is a separate 6,208-face hypothesis also present in the GLBs. Hide it for measured-only review. Scanned surfaces and aligned points govern geometry. Photos supply context.

## Recheck from this directory

Use Python with NumPy, SciPy, Pillow and trimesh. The existing master build environment was used for these checks.

```sh
root="$HOME/Documents/TurboExo scans 2026-12-18"
py="$root/Master assembly 15/Build/.venv/bin/python"
"$py" inventory.py "$root"
"$py" verify.py "$root"
"$py" replay.py "$root" "$root/Scan records/Replay new"
```

The inventory check reports added, changed or missing files. Use `--capture` only to replace the snapshot after reviewing differences. The geometry check writes geometry.tsv. The replay requires a fresh output path. It runs the saved Study 15 scripts with archived Study 11 arrays, the fitted coefficients, and the earlier assembly. It reproduced all nine Study 15 PLYs with identical vertices and face indices. This does not rerun scanner registration, CAD generation or pedal fitting. The saved local test log is `Scan records/Replay 15/report.txt`.

## Known source gaps

The original accelerator rim measurement generator was absent from the saved pad folder. Its table and rim samples survived. Some earlier comparison scripts refer to temporary Master 13/14 files. Use verify.py for the published Master 15 instead. The replay supplies a local coordinate helper and redirects obsolete scratch paths. A full rebuild of Study 11 from original scanner projects still depends on the earlier project configuration, CAD environment and native tools.
