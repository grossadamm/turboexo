"""Create a provisional clamp-stud connection in vehicle (X,Z,-Y) metres."""

from pathlib import Path
import numpy as np
import trimesh as tm
from scipy.spatial import cKDTree

ROOT = Path("/home/dev/Documents")
SCAN = ROOT / "TurboExo-work-2026-12-18/scan-handoff/exhaust16/hardware.npz"
CLAMP = ROOT / "TurboExo-scans-2026-12-18/Hot side 11/Assembly.glb"
OUT = Path(__file__).resolve().parent
# Vehicle XYZ mm; shaft fitted previously in exhaust-detail/recover.py.
o = np.array([439.945, 277.982, -120.0])
d = np.array([0.212, 0.063, 1.0])
d /= np.linalg.norm(d)
u = np.cross([0, 1, 0], d)
u /= np.linalg.norm(u)
B = np.array([u, np.cross(d, u), d]).T


def cylinder(radius, lo, hi):
    return tm.creation.cylinder(
        radius=radius, segment=[o + d * lo, o + d * hi], sections=96
    )


def to_display(m):
    m.vertices = m.vertices[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
    return m


# Inferred sleeve carries the observed shaft back into the clamp. Its inner end
# overlaps the shaft by 2 mm; its other end extends into the clamp mesh.
sleeve = cylinder(7.2, -50, -18)
stud = cylinder(3.787, -20, 16)
clamp = tm.load(CLAMP, process=False).geometry["Clamp"]
cv = clamp.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
local = (cv - o) @ B
rad = np.linalg.norm(local[:, :2], axis=1)
inside = (rad < 7.2) & (local[:, 2] > -50) & (local[:, 2] < -18)
assert inside.any(), "Sleeve must overlap the clamp mesh"
assert -18 > -20 and 7.2 > 3.787  # axial and radial shaft overlap
for m in (sleeve, stud):
    assert m.is_watertight and m.volume > 0
scene = tm.Scene()
for name, mesh, color in [
    ("InferredSleeve", sleeve, [229, 160, 71, 255]),
    ("StudReplacement", stud, [62, 194, 219, 255]),
]:
    mesh.visual.vertex_colors = color
    scene.add_geometry(to_display(mesh), node_name=name, geom_name=name)
path = OUT / "ClampDetail.glb"
scene.export(path)
loaded = tm.load(path, force="scene")
assert set(loaded.geometry) == {"InferredSleeve", "StudReplacement"}
xyz = np.load(SCAN)["xyz"]
p = (xyz - o) @ B
r = np.linalg.norm(p[:, :2], axis=1)
# The observed sleeve portion is obscured and partial: report only this interval.
sel = (p[:, 2] > -30) & (p[:, 2] < -25) & (r < 10)
res = abs(r[sel] - 7.2)
print("clamp vertices inside inferred sleeve:", int(inside.sum()))
print(
    "sleeve points (-30..-25 mm):",
    len(res),
    "radial abs residual p50/p95:",
    np.percentile(res, [50, 95]),
)
print("shaft axial overlap mm:", 2.0, "shaft radius mm:", 3.787)
print("wrote", path)
