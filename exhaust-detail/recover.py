import numpy as np
from pathlib import Path

a = np.load(
    Path.home()
    / "Documents/TurboExo-work-2026-12-18/scan-handoff/exhaust16/hardware.npz"
)
v = np.array([-0.29, 0.36, 1])
v /= np.linalg.norm(v)
u = np.cross([0, 1, 0], v)
u /= np.linalg.norm(u)
B = np.array([u, np.cross(v, u), v]).T
x, y, z = ((a["xyz"] - [385, 329, -149]) @ B).T
k = (np.hypot(x, y) < 19) & (z > -8) & (z < 35)
from scipy.optimize import least_squares

p = np.stack([x, y, z], 1)


def err(t, q):
    d = np.r_[t[2:4], 1]
    d /= np.linalg.norm(d)
    return np.linalg.norm(np.cross(q - [*t[:2], 0], d), axis=1) - t[4]


for l, h in [(-4, 5), (-4, 0), (0, 5)]:
    q = p[k & (z > l) & (z < h)]
    t = least_squares(
        err, [-0.5, 1, 0, 0, 13], args=(q,), loss="cauchy", f_scale=0.18
    ).x
    r = err(t, q)
    print(
        l,
        h,
        len(q),
        t,
        np.percentile(abs(r), [50, 90]),
        np.histogram(
            np.arctan2(q[:, 1] - t[1], q[:, 0] - t[0]), bins=18, range=(-np.pi, np.pi)
        )[0],
    )
    if l == -4 and h == 5:
        T = t
d = B @ np.r_[T[2:4], 1]
d /= np.linalg.norm(d)
u = np.cross([0, 1, 0], d)
u /= np.linalg.norm(u)
C = np.array([u, np.cross(d, u), d]).T
o = np.array([385, 329, -149]) + B @ np.r_[T[:2], 0]
x, y, z = ((a["xyz"] - o) @ C).T
print(o, d)


def hexerr(t, q):
    ang = t[2] + np.arange(6) * np.pi / 3
    return ((q - t[:2]) @ np.array([np.cos(ang), np.sin(ang)])).max(1) - t[3]


for lo, hi in [(10, 14), (10, 12), (12, 14)]:
    m = k & (z > lo) & (z < hi)
    q = np.c_[x[m], y[m]]
    t = least_squares(
        hexerr, [0, 0, -0.06, 9.5], args=(q,), loss="cauchy", f_scale=0.12
    ).x
    print(
        lo,
        len(q),
        t,
        np.percentile(abs(hexerr(t, q)), [50, 90]),
        np.percentile(z[m], [5, 50, 95]),
    )
    if lo == 10 and hi == 14:
        H = t
        ang = t[2] + np.arange(6) * np.pi / 3
        print(
            np.bincount(((q - t[:2]) @ np.array([np.cos(ang), np.sin(ang)])).argmax(1))
        )
m = k & (z > 15.5) & (np.hypot(x, y) < 8)
print("top", np.percentile(z[m], [5, 50, 95]))
import trimesh as tm
import base64

root = Path.home() / "Documents/TurboExo-work-2026-12-18"
q = p[k & (p[:, 2] > -4) & (p[:, 2] < 5)]
theta = np.degrees(np.arctan2(q[:, 1] - T[1], q[:, 0] - T[0]))
print("angle quantiles", np.percentile(theta, [1, 99]))
scene = tm.Scene()


def add(name, mesh, color):
    mesh.visual.vertex_colors = color
    assert mesh.is_watertight and mesh.volume > 0
    mesh.vertices = mesh.vertices[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
    scene.add_geometry(mesh, node_name=name, geom_name=name)


def axial(name, base, axis, start, end, r, color):
    add(
        name,
        tm.creation.cylinder(
            radius=r, segment=[base + axis * start, base + axis * end], sections=64
        ),
        color,
    )


brass = [239, 168, 70, 255]
blue = [62, 194, 219, 255]
axial("Bung", o, d, -5, 6, T[4], blue)
axial("ShoulderEstimate", o, d, 6, 8.8, 13.2, brass)
mesh = tm.creation.cylinder(radius=H[3] / np.cos(np.pi / 6), height=7.2, sections=6)
mesh.apply_transform(tm.transformations.rotation_matrix(H[2] + np.pi / 6, [0, 0, 1]))
mesh.vertices = (mesh.vertices + np.r_[H[:2], 12.4]) @ C.T + o
add("HexEstimate", mesh, brass)
axial(
    "SensorSpan",
    np.array([354.461, 249, -186.865]),
    np.array([-0.032, 1, -0.343]),
    -8,
    8,
    8.824,
    blue,
)
axial(
    "StudSpan",
    np.array([439.945, 277.982, -120]),
    np.array([0.212, 0.063, 1]),
    -14,
    14,
    3.787,
    blue,
)
scene.export("Hardware.glb")
assert len(tm.load("Hardware.glb").geometry) == 5
old = tm.load(root / "scan-handoff/Hot side 11/Assembly.glb", process=False)
for name in ["Bend", "Clamp", "Adapter", "Flex"]:
    mesh = old.geometry[name]
    mesh.visual = tm.visual.ColorVisuals(mesh, vertex_colors=[125, 143, 163, 255])
    scene.add_geometry(mesh, node_name=name, geom_name=name)
scan = a["xyz"][:, [0, 2, 1]] * [0.001, 0.001, -0.001]
scene.add_geometry(tm.points.PointCloud(scan), node_name="Scan", geom_name="Scan")
data = scene.export(file_type="glb")
assert len(tm.load(__import__("io").BytesIO(data), file_type="glb").geometry) == 10
Path("Inspect.html").write_text(
    Path("template.html")
    .read_text()
    .replace("DATAHERE", base64.b64encode(data).decode())
    .replace("JSHERE", Path("/tmp/exhaust-view.js").read_text())
)
