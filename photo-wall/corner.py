from size import trial, corners, c78, np
from rib import ray
import trimesh as tm
from pathlib import Path

out = Path("corner")
out.mkdir(exist_ok=True)
tube = tm.load("PhotoCorridor.glb", process=False).geometry["GreenTube"]
v = tube.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
border = tube.edges_unique[np.bincount(tube.edges_unique_inverse) == 1]
border = border[(abs(v[border, 1] - 46) < 0.001).all(axis=1)]
loop = [border[0, 0], border[0, 1]]
while len(loop) < len(border):
    loop.append(next(j for e in border if loop[-1] in e for j in e if j not in loop))
rim = v[loop]


def unit(a):
    return a / np.linalg.norm(a)


t, _ = trial(16)
section = corners(t, 16, np.array([46.0, 0.0]))
start, ref = section.mean(0)
axis = unit(ref - start)
normal = unit(np.cross(section[1, 0] - section[2, 0], axis))


def cross(a, b):
    x = np.cross(np.cross(*np.c_[a, [1, 1]]), np.cross(*np.c_[b, [1, 1]]))
    return x[:2] / x[2]


def back(uv):
    r = ray(c78, uv)
    c = c78[3]
    return c + r * ((start - c) @ normal / (r @ normal))


upright = np.array([[56.39, 88.63], [25.28, 225.91]])
rail = np.array([[21.78, 251.97], [247.73, 292.01]])
project = c78[1]
nodes = np.array(
    [
        start,
        back(cross(project(np.stack([start, ref])), rail)),
        back(cross(rail, upright)),
        back(upright[0]),
    ]
)
dirs = np.diff(nodes, axis=0)
dirs /= np.linalg.norm(dirs, axis=1)[:, None]
print(nodes, project(nodes), dirs, len(loop))
# Intersect each longitudinal edge with the next bisector plane.
rings = [rim]
for i, d in enumerate(dirs):
    b = unit(d + dirs[i + 1]) if i < 2 else d
    travel = ((nodes[i + 1] - rings[-1]) @ b) / (d @ b)
    assert travel.min() > 0
    rings.append(rings[-1] + travel[:, None] * d)
N = len(rim)
i = np.arange(3 * N)
j = i - i % N + (i + 1) % N
mesh = tm.Trimesh(
    np.vstack(rings),
    np.vstack([np.c_[i, j, i + N], np.c_[j, j + N, i + N]]),
    process=False,
)
mesh.fix_normals()
assert mesh.body_count == 1 and mesh.euler_number == 0 and mesh.is_winding_consistent
assert (
    mesh.area_faces.min() > 0
    and np.sum(np.bincount(mesh.edges_unique_inverse) == 1) == 2 * N
)
for i, d in enumerate(dirs):
    for ring in rings[i : i + 2]:
        off = ring - nodes[i]
        widths = np.ptp(off @ np.stack([normal, np.cross(normal, d)]).T, axis=0)
        assert np.allclose(widths, 16, atol=0.001), widths
mesh.vertices = mesh.vertices[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
mesh.visual.vertex_colors = [198, 142, 247, 255]
scene = tm.Scene()
name = "InferredRailBendUpright"
scene.add_geometry(mesh, node_name=name, geom_name=name)
scene.export(out / "RailCorner.glb")
reloaded = tm.load(out / "RailCorner.glb", process=False).geometry[name]


def edges(m):
    return {tuple(sorted(map(tuple, pair))) for pair in m.vertices[m.edges_unique]}


assert len(edges(reloaded) & edges(tube)) == N
print("Shared edges", N, "triangles", len(mesh.faces))
np.savetxt(
    out / "Stations.csv",
    np.c_[nodes, project(nodes)],
    delimiter=",",
    header="X_mm,Y_mm,Z_mm,u_3078,v_3078",
    comments="",
    fmt="%.6f",
)
q = np.load("/tmp/railother.npy")[:, :3]
for i, d in enumerate(dirs):
    off = q - nodes[i]
    s = off @ d
    k = (s >= 0) & (s <= np.linalg.norm(nodes[i + 1] - nodes[i]))
    distance = np.linalg.norm(np.cross(off[k], d), axis=1)
    print(
        "local scan samples within 12 mm of segment axis", i, int((distance < 12).sum())
    )
