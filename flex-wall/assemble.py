from data import *
import trimesh as tm, base64
from scipy.spatial import cKDTree

a = np.load("panel.npz")
P = a["points"]
f = a["faces"]
support = a["support"]


def grid(p):
    h, w = p.shape[:2]
    i = np.arange(h * w).reshape(h, w)[:-1, :-1].ravel()
    return tm.Trimesh(
        p.reshape(-1, 3),
        np.vstack([np.c_[i, i + 1, i + w], np.c_[i + 1, i + w + 1, i + w]]),
        process=False,
    )


def gl(v):
    return v[:, [0, 2, 1]] * [0.001, 0.001, -0.001]


def vehicle(m):
    return m.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]


def add(name, mesh, c):
    mesh.visual = tm.visual.ColorVisuals(mesh, vertex_colors=[*c, 255])
    scene.add_geometry(mesh, node_name=name, geom_name=name)


# Subdivide the inside wall along matching Z stations at the new seam.
W = g["W"][-65:, :, :]
stations = P[P[:, 0, 2] <= -218, 0, 2]
extra = []
for j in range(84, 138):
    for z0 in stations[(stations > W[-1, j, 2]) & (stations < W[-1, j + 1, 2])]:
        u = (z0 - W[-1, j, 2]) / (W[-1, j + 1, 2] - W[-1, j, 2])
        extra.append((j, u))
rows = []
for j in range(139):
    rows.append(W[:, j])
    for col, u in extra:
        if col == j:
            rows.append(W[:, j] * (1 - u) + W[:, j + 1] * u)
ww = np.stack(rows, axis=1)
ww[-1, 84:] = P[: len(stations), 0]
toe = g["B"][:-5, :120]
side = grid(ww)
base = grid(toe)
panel = tm.Trimesh(P.reshape(-1, 3), f, process=False)
joined = tm.util.concatenate([base, side, panel])
joined.merge_vertices()
joined.fix_normals()
print(
    "joined",
    joined.euler_number,
    joined.body_count,
    joined.is_winding_consistent,
    np.bincount(joined.edges_unique_inverse).max(),
)
assert (
    joined.euler_number == 1
    and joined.body_count == 1
    and joined.is_winding_consistent
    and np.bincount(joined.edges_unique_inverse).max() == 2
)
joined.vertices = joined.vertices @ G.T + O
joined.export("JoinedScanner.ply")
scene = tm.Scene()
for k, m in [("Toe", base), ("Tunnel", side)]:
    m.vertices = gl(m.vertices)
    add(k, m, [100, 135, 157])
panel.vertices = gl(panel.vertices)
for name, mask, c in [
    ("Observed", support, [42, 188, 174]),
    ("Bridge", ~support, [231, 159, 76]),
]:
    m = panel.submesh([np.flatnonzero(mask)], append=True, repair=False)
    add(name, m, c)
scene.export("Footwell.glb")
old = tm.load(root / "Hot side 11/Assembly.glb", process=False)
# Seat the two hidden channel rings on the corresponding adapter shoulders.
cl = old.geometry["Clamp"]
ad = old.geometry["Adapter"]
d = np.array([-1.0, -0.017, 0.17])
d /= np.linalg.norm(d)
delta = vehicle(ad) - [429, 320.6, -188.7]
for ring, station in [(9, 1), (10, -1)]:
    target = ad.vertices[
        (abs(delta @ d - station) < 0.2)
        & (np.linalg.norm(np.cross(delta, d), axis=1) > 39)
    ]
    sl = slice(ring * 96, (ring + 1) * 96)
    _, j = cKDTree(target).query(cl.vertices[sl])
    assert len(np.unique(j)) == 96
    cl.vertices[sl] = target[j]
assert cl.is_volume
for name in ["Bend", "Flex", "Braid", "Collar", "Clamp", "Adapter"]:
    add(
        name,
        old.geometry[name],
        [146, 158, 176] if name not in ["Braid", "Collar", "Flex"] else [157, 128, 99],
    )
for path in ["../exhaust-detail/Hardware.glb", "SensorDetail.glb", "ClampDetail.glb"]:
    assert Path(path).exists()
    if Path(path).exists():
        for name, m in tm.load(path, process=False).geometry.items():
            if name == "StudSpan":
                continue
            add(name, m, [206, 215, 220] if "Estimate" not in name else [200, 158, 104])
scene.export("Corridor.glb")
for name, v in [
    ("WallScan", a["scan"][:, :3]),
    (
        "HardwareScan",
        np.load(
            Path.home()
            / "Documents/TurboExo-work-2026-12-18/scan-handoff/exhaust16/hardware.npz"
        )["xyz"],
    ),
]:
    scene.add_geometry(tm.points.PointCloud(gl(v)), node_name=name, geom_name=name)
data = scene.export(file_type="glb")
Path("Inspect.html").write_text(
    Path("template.html")
    .read_text()
    .replace("DATAHERE", base64.b64encode(data).decode())
    .replace("JSHERE", Path("/tmp/flex-wall.js").read_text())
)
