from match import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
import trimesh as tm
from matplotlib.tri import Triangulation, LinearTriInterpolator
from crop import root


def base(x, s):
    y0 = np.interp(
        x,
        [320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540],
        [341, 347, 351, 356, 362, 367, 373, 378, 384, 391, 397, 403],
    )
    roof = (s + 32 + 0.14 * (x - 400) + 0.045 * 430) / 1.045
    wall = y0 + np.maximum(0, s - y0 + 130) * np.clip((x - 368) * 0.00165, 0, 0.245)
    prior = np.maximum(roof, wall)
    return prior + np.clip((336 - x) / 38, 0, 1) * np.clip(0.30 * (s - 199), -15, 12)


q = np.load("/tmp/shieldall.npy")
x, y, z, n, m, l = q.T
s = y + z
k = (
    (x > 286)
    & (x < 540)
    & (y > 320)
    & (y < 495)
    & (z > -183)
    & (z < -14)
    & (l - m > 0.58)
    & (abs(y - base(x, s)) < 13)
)
k &= ~((x > 355) & (x < 410) & (z < -110) & (y < base(x, s) - 5))
pts = q[k]
x, y, z, n, m, l = pts.T
s = y + z
test = ((np.floor(x / 5) + 3 * np.floor(s / 5)) % 7) == 0
uv = np.c_[x, s]
tree = cKDTree(uv[~test])
X, T = np.meshgrid(np.arange(288, 531, 1.5), np.linspace(0, 1, 203))
S = (base(X, 150) - 161) * (1 - T) + T * (475 - 34 - 0.14 * (X - 400))
D, I = tree.query(np.c_[X.ravel(), S.ravel()], k=14)
r = (y - base(x, s))[~test]
e = np.median(r[I], axis=1).reshape(X.shape)
w = np.exp(-((D[:, 4].reshape(X.shape) / 3) ** 2))
for sigma in [12, 5, 1.8, 0.64]:
    a = gaussian_filter(e * w, sigma)
    b = gaussian_filter(w, sigma)
    e = a / (b + 0.001) if sigma == 12 else (a + last * 0.018) / (b + 0.018)
    last = e
    e = np.median(r[I], axis=1).reshape(X.shape)
Y = base(X, S) + last
P = np.stack([X, Y, S - Y], axis=2)
i = np.arange(X.size).reshape(X.shape)[:-1, :-1].ravel()
j = X.shape[1]
f = np.vstack([np.c_[i, i + 1, i + j], np.c_[i + 1, i + j + 1, i + j]])
xc = X.ravel()[f].mean(1)
sc = S.ravel()[f].mean(1)
f = f[(xc >= 330) | (sc < 238)]
wall = tm.Trimesh(P.reshape(-1, 3), f, process=False)
dist, idx = cKDTree(pts[:, :3]).query(wall.triangles_center, k=15)
support = (
    (dist < 2.5) & (np.einsum("ijk,ik->ij", pts[idx, 3:], wall.face_normals) > 0.88)
).sum(1) >= 3
print(len(pts), wall.area, wall.area_faces[support].sum(), support.mean())
evalY = LinearTriInterpolator(Triangulation(X.ravel(), S.ravel(), f), Y.ravel())
err = abs(evalY(x[test], s[test]) - y[test])
print("test", err.count(), np.percentile(err.compressed(), [50, 95]))
for u, v in [
    ([635, 248], [571, 209]),
    ([739, 383], [619, 371]),
    ([888, 502], [703, 531]),
]:
    pt, gap = tri(u, v)
    print("photo", pt, gap, "Y error", float(evalY(pt[0], pt[1] + pt[2]) - pt[1]))


def gl(v):
    return v[:, [0, 2, 1]] * [0.001, 0.001, -0.001]


scene = tm.Scene()


def add(name, m, c):
    m.visual = tm.visual.ColorVisuals(m, vertex_colors=[*c, 255])
    scene.add_geometry(m, node_name=name, geom_name=name)


wall.vertices = gl(wall.vertices)
for name, b in [("ShieldFit", support), ("ShieldFill", ~support)]:
    add(
        name,
        wall.submesh([np.where(b)[0]], append=True, repair=False),
        [206, 163, 67] if name == "ShieldFit" else [172, 131, 57],
    )
scene.export("Shield.glb")
np.save("/tmp/goldscan.npy", pts[:, :3])
