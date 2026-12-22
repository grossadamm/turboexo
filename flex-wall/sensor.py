"""Rebuild inferred bung and O2-span connections to the reconstructed bend.

Inputs are the same scan points and existing hardware/bend meshes as recover.py.
Coordinates during fitting are scan millimetres; exported coordinates are X,Z,-Y
in metres. Run with numpy, scipy and trimesh installed.
"""

from pathlib import Path
import numpy as np
import trimesh as tm
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
HOME = Path.home()
points = np.load(
    HOME / "Documents/TurboExo-work-2026-12-18/scan-handoff/exhaust16/hardware.npz"
)["xyz"]
bend_path = HOME / "Documents/TurboExo-scans-2026-12-18/Hot side 11/Assembly.glb"
bend = tm.load(bend_path, process=False).geometry["Bend"]
hardware = tm.load(HERE.parent / "exhaust-detail/Hardware.glb", process=False)
# Existing GLBs are vehicle X,Z,-Y metres. Invert into scan millimetres.
tri = bend.triangles[:, :, [0, 2, 1]] * [1000, -1000, 1000]


def unit(a):
    return np.asarray(a, float) / np.linalg.norm(a)


def basis(d):
    u = unit(np.cross([0, 1, 0], d))
    return u, np.cross(d, u)


# Repeat the robust cylindrical scan fit used to make Hardware.glb/Bung.
v = unit([-0.29, 0.36, 1])
u, w = basis(v)
B = np.array([u, w, v]).T
p = (points - [385, 329, -149]) @ B
x, y, z = p.T
mask = (np.hypot(x, y) < 19) & (z > -4) & (z < 5)


def residual(t, q):
    d = unit([t[2], t[3], 1])
    return np.linalg.norm(np.cross(q - [t[0], t[1], 0], d), axis=1) - t[4]


t = least_squares(
    residual, [-0.5, 1, 0, 0, 13], args=(p[mask],), loss="cauchy", f_scale=0.18
).x
bung_o = np.array([385, 329, -149]) + B @ [t[0], t[1], 0]
bung_d = unit(B @ [t[2], t[3], 1])

# Ray/triangle intersection over the fitted bend mesh, no spatial-index dependency.
e1 = tri[:, 1] - tri[:, 0]
e2 = tri[:, 2] - tri[:, 0]


def bend_hits(origin, direction):
    h = np.cross(direction, e2)
    a = np.einsum("ij,ij->i", e1, h)
    valid = np.abs(a) > 1e-10
    f = np.divide(1, a, out=np.zeros_like(a), where=valid)
    s = origin - tri[:, 0]
    u = f * np.einsum("ij,ij->i", s, h)
    q = np.cross(s, e1)
    v = f * np.einsum("j,ij->i", direction, q)
    dist = f * np.einsum("ij,ij->i", e2, q)
    valid &= (u >= 0) & (v >= 0) & (u + v <= 1)
    return dist[valid]


def connection(name, origin, axis, radius, start, expected_hit, sign):
    """Circular sides match the existing cylinder; far rim penetrates bend 0.5 mm."""
    origin, axis = np.asarray(origin), unit(axis)
    u, v = basis(axis)
    angles = np.arange(64) * 2 * np.pi / 64
    radial = radius * (np.cos(angles)[:, None] * u + np.sin(angles)[:, None] * v)
    ends = []
    for offset in radial:
        hits = bend_hits(origin + offset, axis)
        assert len(hits), f"{name}: ring ray misses bend"
        hit = hits[np.argmin(np.abs(hits - expected_hit))]
        assert abs(hit - expected_hit) < 10, f"{name}: wrong bend intersection"
        ends.append(hit)
    ends = np.asarray(ends)
    # Start overlaps the original cylinder; the other end overlaps the pipe.
    assert np.all(sign * (ends - start) > 0)
    far = ends + sign * 0.5
    vertices = np.vstack(
        [
            origin + radial + start * axis,
            origin + radial + far[:, None] * axis,
            origin + start * axis,
            origin + np.mean(far) * axis,
        ]
    )
    faces = []
    for i in range(64):
        j = (i + 1) % 64
        faces.extend(
            [[i, j, 64 + j], [i, 64 + j, 64 + i], [128, j, i], [129, 64 + i, 64 + j]]
        )
    mesh = tm.Trimesh(vertices=vertices, faces=faces, process=True)
    tm.repair.fix_normals(mesh)
    assert mesh.is_watertight and mesh.volume > 0
    mesh.visual.vertex_colors = [225, 167, 89, 255]
    mesh.vertices = mesh.vertices[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
    print(
        f"{name}: bend rim axial range {ends.min():.3f} to {ends.max():.3f} mm; bend overlap 0.5 mm"
    )
    return mesh


scene = tm.Scene()
# Original bung cylinder spans -5..6 mm; overlap its end by 0.2 mm.
bung = connection("BungConnectionEstimate", bung_o, bung_d, t[4], -4.8, -7.5, -1)
# Original SensorSpan axis was not normalized in recover.py, and spans +/-8*norm(axis).
sensor_axis = np.array([-0.032, 1, -0.343])
sensor_end = 8 * np.linalg.norm(sensor_axis)
from seat import fit

so = np.array([354.461, 249, -186.865])
hexfit, hu, hv, hd = fit(so, sensor_axis, 11, 17, 11)


def axial(radius, lo, hi, sections=64):
    m = tm.creation.cylinder(radius=radius, height=hi - lo, sections=sections)
    if sections == 6:
        m.apply_transform(
            tm.transformations.rotation_matrix(hexfit[2] + np.pi / 6, [0, 0, 1])
        )
        m.vertices[:, :2] += hexfit[:2]
    m.vertices = (m.vertices + [0, 0, (lo + hi) / 2]) @ np.stack([hu, hv, hd]) + so
    m.vertices = m.vertices[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
    return m


local = (points - so) @ np.stack([hu, hv, hd]).T
rad = np.hypot(local[:, 0], local[:, 1])
sel = (local[:, 2] > 21) & (local[:, 2] < 28) & (abs(rad - 13) < 1.5)
radius = np.median(rad[sel])
print("seat", sel.sum(), radius, np.percentile(abs(rad[sel] - radius), [50, 95]))
sensor = connection("SensorSeat", so, sensor_axis, radius, 19.6, 31, 1)
parts = {
    "BungConnectionEstimate": bung,
    "SensorSeat": sensor,
    "SensorNeckEstimate": axial(8.87, sensor_end - 0.2, 10.4),
    "SensorHex": axial(hexfit[3] / np.cos(np.pi / 6), 10.1, 17.9, 6),
    "SensorRingEstimate": axial(11, 17.7, 19.9),
}
for name, mesh in parts.items():
    scene.add_geometry(mesh, node_name=name, geom_name=name)
out = HERE / "SensorDetail.glb"
scene.export(out)
loaded = tm.load(out, process=False)
assert set(loaded.geometry) == set(parts)
assert all(m.is_watertight for m in loaded.geometry.values())
for name, original in [
    ("BungConnectionEstimate", "Bung"),
    ("SensorNeckEstimate", "SensorSpan"),
]:
    a, b = loaded.geometry[name].bounds, hardware.geometry[original].bounds
    assert np.all(a[1] >= b[0]) and np.all(b[1] >= a[0])
