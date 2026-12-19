from data import *
import trimesh as tm
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter
from scipy.interpolate import RegularGridInterpolator
from matplotlib.tri import Triangulation, LinearTriInterpolator

W = g["W"][-1, 84:]
B = g["B"][-6, :120]
# Preserve every original seam vertex. Add stations through the shoulder.
Z = np.unique(np.r_[W[:, 2], -339, -338.5, -338, -337, -336, np.arange(-217, -68, 1.5)])
Y0 = np.interp(Z, W[:, 2], W[:, 1])
Y1 = np.interp(Z, [-345, -260, -175, -69], [B[-1, 1], B[-1, 1], 360, 360])
U = (B[:, 1] - B[0, 1]) / (B[-1, 1] - B[0, 1])
Y = Y0[:, None] + U * (Y1 - Y0)[:, None]
Z = np.broadcast_to(Z[:, None], Y.shape)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


test = ((np.floor(y / 4) + 3 * np.floor(z / 4)) % 7) == 0
main = (
    (y > 270)
    & (y < 440)
    & (z > -336)
    & (z < -254)
    & (n < -0.72)
    & (abs(x - 219 - 0.46 * (z + 330)) < 2.5)
    & (abs(l - 0.39) < 0.22)
)


def plane(t, y, z):
    return t[0] + t[1] * (z + 330) + t[2] * (y - 330)


k = main & ~test
t = least_squares(
    lambda t: plane(t, y[k], z[k]) - x[k], [219, 0.46, 0], loss="soft_l1", f_scale=0.15
).x
print("rise", t, "angle from vertical", np.degrees(np.arctan(t[1])))


def prior(y, z):
    lower = plane(t, y, z)
    wall = 289.27 + 0.104706 * z + 0.00129 * (y - 300) + 0.33 * np.minimum(0, -100 - z)
    high = lower + smooth((z + 255) / 70) * (wall - lower)
    toe = np.interp(y, B[:, 1], B[:, 0]) + 0.60 * (z - B[0, 2])
    high = toe + smooth((z + 340) / 3.5) * (high - toe)
    low = 208.1 + 0.114 * (z + 333)
    low = low - (3.1 + 0.02 * (z + 305)) * smooth(
        (y - (237 - 0.15 * (z + 300))) / 3
    ) * (1 - smooth((z + 271) / 7))
    low = toe + smooth((z + 344.42) / 10) * (low - toe)
    low += smooth((z + 210) / 52) * (
        237.44 + 0.122 * (z + 120) - 0.007 * (y - 225) - low
    )
    left = np.interp(
        z, [-345, -319, -290, -260, -210, -160], [261, 265, 256, 250, 247, 241]
    )
    right = np.interp(
        z, [-345, -319, -290, -260, -210, -160], [277, 283, 282, 277, 268, 250]
    )
    return low + smooth((y - left) / (right - left)) * (high - low)


X = prior(Y, Z)
# Only use returns consistent with each face, avoiding pedal and loom points.
strip = (
    (y > 207)
    & (y < 266)
    & (z > -335)
    & (z < -202)
    & (n < -0.74)
    & (abs(x - prior(y, z)) < 2.6)
    & (y < np.interp(z, [-335, -320, -285, -265, -202], [260, 267, 254, 251, 247]))
)
outer = (
    (z > -185)
    & (z < -69)
    & (n > 0.78)
    & (y < 365)
    & (y > 247)
    & (abs(x - prior(y, z)) < 2.2)
)
inset = (
    (y > 205)
    & (y < 241)
    & (z > -160)
    & (z < -94)
    & (n > 0.8)
    & (abs(x - prior(y, z)) < 1.3)
)
for name, mask in [
    ("strip", strip),
    ("rise", main),
    ("outer", outer),
    ("inset", inset),
]:
    k = mask & ~test
    uv = np.c_[y[k], z[k]]
    d, i = cKDTree(uv).query(np.c_[Y.ravel(), Z.ravel()], k=12)
    delta = (x[k] - prior(*uv.T))[i]
    correction = np.median(delta, axis=1) * smooth((7 - d[:, 5]) / 5)
    X += gaussian_filter(correction.reshape(X.shape), 0.6)
X[:, 0] += (np.interp(Z[:, 0], W[:, 2], W[:, 0]) - X[:, 0]) * (Z[:, 0] <= -218)
X[0] = B[:, 0]
P = np.stack([X, Y, Z], axis=2)
P[0] = B
for v in W:
    P[np.argmin(abs(Z[:, 0] - v[2])), 0] = v
h, width = X.shape
i = np.arange(h * width).reshape(X.shape)[:-1, :-1].ravel()
f = np.vstack([np.c_[i, i + 1, i + width], np.c_[i + 1, i + width + 1, i + width]])
mesh = tm.Trimesh(P.reshape(-1, 3), f, process=False)
assert (
    mesh.euler_number == 1
    and mesh.body_count == 1
    and mesh.area_faces.min() > 0
    and mesh.is_winding_consistent
)
print(
    "seams",
    cKDTree(mesh.vertices).query(np.vstack([W, B]))[0].max(),
    "Euler",
    mesh.euler_number,
    "faces",
    len(f),
)


def evaluator(v, f):
    return LinearTriInterpolator(Triangulation(v[:, 1], v[:, 2], f), v[:, 0])


predict = evaluator(mesh.vertices, f)
old = tm.load(root / "Hot side 11/Assembly.glb")
prev = tm.util.concatenate([old.geometry[s] for s in ("ReturnFill", "ReturnFit")])
prev.merge_vertices()
previous = evaluator(prev.vertices[:, [0, 2, 1]] * [1000, -1000, 1000], prev.faces)
for name, mask in [
    ("strip", strip),
    ("rise", main),
    ("outer", outer),
    ("inset", inset),
]:
    k = mask & test
    e = abs(predict(y[k], z[k]) - x[k])
    a = abs(previous(y[k], z[k]) - x[k])
    common = ~(np.ma.getmaskarray(e) | np.ma.getmaskarray(a))
    print(name, mask.sum(), e.count(), np.percentile(e.compressed(), [50, 95]))
    if common.any():
        print(
            "common",
            common.sum(),
            [np.percentile(r[common].data, [50, 95]) for r in [a, e]],
        )
# Distance and face direction must agree on multiple points.
s = q[(x > 190) & (x < 292) & (y < 440) & (y > 190) & (z > -350) & (z < -65)]
d, idx = cKDTree(s[:, :3]).query(mesh.triangles_center, k=18)
dots = np.einsum("ijk,ik->ij", s[idx, 3:], mesh.face_normals)
engine = mesh.triangles_center[:, 2] > -195
support = ((d < 2.5) & (dots * np.where(engine, 1, -1)[:, None] > 0.90)).sum(1) >= 3
print("area", mesh.area, "supported", mesh.area_faces[support].sum())
mesh.export("PanelVehicle.ply")
np.savez("panel.npz", points=P, faces=f, support=support, scan=s.astype("f4"))
