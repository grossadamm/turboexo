from wall import *

scene = tm.load("PhotoCorridor.glb", process=False)
for name, obj in scene.geometry.items():
    if name.startswith(("Shield", "Foil", "Green")) or name in (
        "Observed",
        "Bridge",
        "Toe",
        "Tunnel",
    ):
        continue
    v = obj.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
    u, r, h = v.T
    diff = evalY(u, r + h) - r
    if diff.count():
        assert diff.min() > 0, name
# Sample each triangle at vertices, centroid and edge midpoints.
for name, obj in scene.geometry.items():
    if name.startswith(("Shield", "Foil", "Green")) or name in (
        "Observed",
        "Bridge",
        "Toe",
        "Tunnel",
    ):
        continue
    v = np.vstack(
        [
            obj.vertices,
            obj.triangles_center,
            obj.vertices[obj.edges_unique].mean(axis=1),
        ]
    )[:, [0, 2, 1]] * [1000, -1000, 1000]
    u, r, h = v.T
    diff = evalY(u, r + h) - r
    if diff.count():
        assert diff.min() > 0, name
print("hardware sample check passed")
from rib import c77, intersect, cams

pt = intersect(c77, [461, 527], 258.389, 0.107345)
pred = cams[0][1](pt[None])[0]
print("Lower mark cross-check", pred, "offset", np.linalg.norm(pred - [261, 320]))
assert np.linalg.norm(pred - [261, 320]) < 3
for name, other in [
    ("GreenFace", ["GreenFold"]),
    ("GreenFold", ["GreenReturn"]),
    ("GreenReturn", ["Bridge", "Observed"]),
]:
    src = scene.geometry[name]
    v = np.vstack([scene.geometry[n].vertices for n in other])
    d = cKDTree(v).query(src.vertices)[0] * 1000
    assert (d < 0.001).sum() >= 110
    print(name, "shared vertices", int((d < 0.001).sum()))
green = tm.load("GreenWall.glb", process=False)
assert len(green.geometry) == 7
joined = tm.util.concatenate(list(green.geometry.values()))
joined.merge_vertices()
assert joined.body_count == 1 and joined.area_faces.min() > 0
for a, b, minimum in [
    ("GreenLip", "GreenFace", 81),
    ("GreenTube", "GreenSheet", 2),
    ("GreenSheet", "GreenLip", 81),
    ("GreenJoin", "GreenFace", 13),
    ("GreenJoin", "GreenTube", 16),
]:

    def edges(key):
        m = scene.geometry[key]
        return {
            tuple(sorted(tuple(v) for v in edge)) for edge in m.vertices[m.edges_unique]
        }

    common = len(edges(a) & edges(b))
    print(a, b, common, "shared edges")
    assert common == minimum - 1
# Every unpaired edge of the tube must belong to the far study cut or its join.
tube = scene.geometry["GreenTube"]
boundary = tube.edges_unique[np.bincount(tube.edges_unique_inverse) == 1]
near = {
    tuple(sorted(tuple(v) for v in pair))
    for pair in tube.vertices[boundary]
    if not np.allclose(pair[:, 2], -0.046)
}
assert near == edges("GreenJoin") & edges("GreenTube")
print("Full mitre perimeter matched")
