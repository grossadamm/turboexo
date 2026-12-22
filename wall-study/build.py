from crop import root, O, G, np, Path
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
import trimesh as tm, base64

q = np.load("/tmp/wallcrop.npy")
x, y, z, n, m, l = q.T
scene = tm.Scene()


def add(name, mesh, color):
    mesh.visual = tm.visual.ColorVisuals(mesh, vertex_colors=[*color, 255])
    scene.add_geometry(mesh, node_name=name, geom_name=name)


def gl(p):
    return p[:, [0, 2, 1]] * [0.001, 0.001, -0.001]


def patch(name, mask, limit, color):
    p = q[mask, :3]
    train = np.arange(len(p)) % 5 != 0
    tree = cKDTree(p[train, 1:])

    def fit(uv):
        dist, idx = tree.query(uv, 12)
        a = p[train][idx]
        off = a[:, :, 1:] - uv[:, None, :]
        design = np.concatenate([np.ones((*off.shape[:2], 1)), off], axis=2)
        w = 1 / (0.8 + dist**2)
        for i in range(3):
            left = design.transpose(0, 2, 1) * w[:, None, :]
            t = np.linalg.solve(
                left @ design + np.diag([0, 0.05, 0.05]), left @ a[:, :, :1]
            )
            residual = (design @ t - a[:, :, :1])[:, :, 0]
            w = 1 / (0.8 + dist**2) / (1 + (residual / 0.22) ** 2)
        return t[:, 0, 0], (dist[:, 4] < limit) & (dist[:, 0] < limit * 0.65) & (
            np.median(abs(residual), axis=1) < 0.3
        )

    test = p[~train]
    pred, ok = fit(test[:, 1:])
    print(
        name,
        len(p),
        ok.sum(),
        len(test),
        "heldout abs X median P95",
        np.percentile(abs(pred[ok] - test[ok, 0]), [50, 95]),
    )
    if name == "FirewallFold":
        old = tm.load(root / "Hot side 11/Assembly.glb").geometry["Firewall"]
        v = old.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
        common = ok & (cKDTree(v[:, 1:]).query(test[:, 1:])[0] < 1.5)
        a, b, c = test[common].T
        print(
            "common",
            len(a),
            "old",
            np.percentile(
                abs(a - (289.27 + 0.104706 * c + 0.00129 * (b - 300))), [50, 95]
            ),
            "new",
            np.percentile(abs(a - pred[common]), [50, 95]),
        )
        planes = []
        for low, high in [(-144, -108), (-94, -74)]:
            a, b, c = p[train & (p[:, 2] > low) & (p[:, 2] < high) & (p[:, 1] < 330)].T
            t = least_squares(
                lambda t: a - t[0] - t[1] * (c + 100) - t[2] * (b - 300),
                [279, 0, 0],
                loss="soft_l1",
                f_scale=0.15,
            ).x
            print("X at Z -100, dX/dZ, dX/dY", t)
            planes.append(t)
        a, b = planes
        print(
            "intersection at Y300",
            -100 + (b[0] - a[0]) / (a[1] - b[1]),
            "angle",
            np.degrees(np.arctan(a[1]) - np.arctan(b[1])),
        )
    else:
        a, b, c = p[train].T
        print(
            "plane X at Z -120, dX/dZ, dX/dY",
            least_squares(
                lambda t: a - t[0] - t[1] * (c + 120) - t[2] * (b - 225),
                [237, 0.1, 0],
                loss="soft_l1",
                f_scale=0.15,
            ).x,
        )
    u, v = np.meshgrid(
        *[np.arange(np.floor(s.min()), np.ceil(s.max()) + 1) for s in p[:, 1:].T]
    )
    uv = np.c_[u.ravel(), v.ravel()]
    a, ok = fit(uv)
    w = u.shape[1]
    i = np.arange(u.size).reshape(u.shape)[:-1, :-1].ravel()
    f = np.vstack([np.c_[i, i + 1, i + w], np.c_[i + 1, i + w + 1, i + w]])
    f = f[ok[f].all(1) & (np.ptp(a[f], axis=1) < 1.4)]
    mesh = tm.Trimesh(np.c_[a, uv], f, process=False)
    mesh.remove_unreferenced_vertices()
    mesh = tm.util.concatenate(
        [
            part
            for part in mesh.split(only_watertight=False, repair=False)
            if len(part.faces) > 35
        ]
    )
    print("area mm2", mesh.area, "bounds", mesh.bounds, "faces", len(mesh.faces))
    scan = mesh.copy()
    scan.vertices = mesh.vertices @ G.T + O
    scan.export(name + ".ply")
    from matplotlib.tri import Triangulation, LinearTriInterpolator

    def evaluate(v, f):
        return LinearTriInterpolator(Triangulation(v[:, 1], v[:, 2], f), v[:, 0])(
            *test[:, 1:].T
        )

    actual = evaluate(mesh.vertices, mesh.faces)
    print(
        "export interpolation N, median and P95",
        actual.count(),
        np.percentile(abs(actual - test[:, 0]).compressed(), [50, 95]),
    )
    if name == "FirewallFold":
        prev = evaluate(old.vertices[:, [0, 2, 1]] * [1000, -1000, 1000], old.faces)
        common = ~(np.ma.getmaskarray(actual) | np.ma.getmaskarray(prev))
        print(
            "both meshes",
            common.sum(),
            *[
                np.percentile(abs(t[common] - test[common, 0]).data, [50, 95])
                for t in (prev, actual)
            ],
        )
    mesh.vertices = gl(mesh.vertices)
    add(name, mesh, color)


r = x - (289.27 + 0.104706 * z + 0.00129 * (y - 300) + 0.33 * np.minimum(0, -100 - z))
patch(
    "FirewallFold",
    (abs(r) < 2.2) & (n > 0.78) & (y > 245) & (y < 366) & (z > -185) & (z < -69),
    2.2,
    [35, 184, 168],
)
patch(
    "Inset",
    (abs(x - 237.5 - 0.114 * (z + 120)) < 1.3)
    & (n > 0.8)
    & (y > 194)
    & (y < 245)
    & (z > -160)
    & (z < -94),
    4,
    [92, 191, 239],
)
scene.export("Walls.glb")
old = tm.load(root / "Hot side 11/Assembly.glb")
for name in [
    "Firewall",
    "Bend",
    "Flex",
    "Braid",
    "Collar",
    "Clamp",
    "Adapter",
    "ReturnFill",
    "ReturnFit",
]:
    add(
        name,
        old.geometry[name],
        [242, 160, 63]
        if name in ["Braid", "Collar", "Flex", "ReturnFill", "ReturnFit"]
        else [152, 164, 183],
    )
for name in ["Supported", "Inferred", "Curved strip"]:
    mesh = tm.load(root / "Footwell study 11" / (name + ".ply"), process=False)
    mesh.vertices = gl((mesh.vertices - O) @ G)
    add(
        name.replace(" ", ""),
        mesh,
        [236, 159, 64] if name == "Inferred" else [101, 139, 180],
    )
for name, mesh in tm.load("../exhaust-detail/Hardware.glb").geometry.items():
    add(name, mesh, [196, 203, 212])
k = (x > 190) & (x < 306) & (y < 380) & (y > 188) & (z < -62) & (z > -355)
scene.add_geometry(
    tm.points.PointCloud(gl(q[k, :3])), node_name="Scan", geom_name="Scan"
)
print("scan", k.sum())
data = scene.export(file_type="glb")
Path("Inspect.html").write_text(
    Path("template.html")
    .read_text()
    .replace("DATAHERE", base64.b64encode(data).decode())
    .replace("JSHERE", Path("/tmp/wall.js").read_text())
)
