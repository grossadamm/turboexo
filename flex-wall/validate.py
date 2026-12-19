import numpy as np, trimesh as tm
from scipy.spatial import cKDTree

s = tm.load("Corridor.glb", process=False).geometry
for m in s.values():
    m.vertices *= 1000
for names in [
    "StudReplacement InferredSleeve Clamp Adapter Bend Flex Braid Collar",
    "SensorSpan SensorNeckEstimate SensorHex SensorRingEstimate SensorSeat Bend",
    "HexEstimate ShoulderEstimate Bung BungConnectionEstimate Bend",
]:
    for a, b in zip(names.split(), names.split()[1:]):
        x, y = s[a].copy(), s[b].copy()
        x.merge_vertices()
        y.merge_vertices()
        d = cKDTree(x.vertices).query(y.vertices)[0]
        print(
            a,
            b,
            "matches",
            sum(d < 0.001),
            "min",
            round(d.min(), 4),
            "solids",
            x.is_volume,
            y.is_volume,
            end=" ",
        )
        if x.is_volume and y.is_volume:
            print(
                "overlap",
                round(tm.boolean.intersection([x, y], engine="manifold").volume, 5),
            )
        else:
            print()
        if (a, b) in [
            ("HexEstimate", "ShoulderEstimate"),
            ("ShoulderEstimate", "Bung"),
        ]:
            axis = np.array([-0.23954506, 0.93043993, -0.27730794])
            gap = (x.vertices @ axis).min() - (y.vertices @ axis).max()
            assert abs(gap) < 0.001
            print("cap gap mm", gap)
        elif b == "Bend" and a != "Adapter":
            # Verify the final display mesh crosses the bend along every side segment.
            tri = y.triangles
            e1 = tri[:, 1] - tri[:, 0]
            e2 = tri[:, 2] - tri[:, 0]
            vertices = s[a].vertices
            for start, end in zip(vertices[:64], vertices[64:128]):
                direction = end - start
                h = np.cross(direction, e2)
                det = (e1 * h).sum(1)
                inv = np.divide(1, det, out=np.zeros_like(det), where=abs(det) > 1e-10)
                diff = start - tri[:, 0]
                p = np.cross(diff, e1)
                u = (diff * h).sum(1) * inv
                v = (p * direction).sum(1) * inv
                t = (p * e2).sum(1) * inv
                assert ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)).any()
            print("64 / 64 intersections")
        elif x.is_volume and y.is_volume:
            assert tm.boolean.intersection([x, y], engine="manifold").volume > 0
        else:
            assert sum(d < 0.001) >= 96
