import trimesh as tm
from size import trial, corners, np, fit, c78, q


def grid(rows):
    h, w = rows.shape[:2]
    i = np.arange(h * w).reshape(h, w)[:-1, :-1].ravel()
    faces = np.vstack([np.c_[i, i + 1, i + w], np.c_[i + 1, i + w + 1, i + w]])
    return tm.Trimesh(rows.reshape(-1, 3), faces, process=False)


def extend(rib, size=16.0):
    edge = rib.vertices[::2, [0, 2, 1]] * [1000, -1000, 1000]
    t, res = trial(size)

    def boundary(z):
        return np.interp(z, edge[:, 2], edge[:, 1])

    # Mitre against the sloping left boundary of GreenFace.
    first = corners(t, size, np.array([46.0]))[:, 0]
    end = first.copy()
    for _ in range(6):
        end = np.stack(
            [
                corners(t, size, np.array([boundary(pt[2])]))[j, 0]
                for j, pt in enumerate(end)
            ]
        )
    # Outer square section checked perpendicular to its axis, before trimming.
    axis = np.array([t[2], 1, t[3]])
    axis /= np.linalg.norm(axis)
    normal_section = first - (first @ axis)[:, None] * axis
    spans = np.roll(normal_section, 1, axis=0) - normal_section
    assert np.allclose(np.linalg.norm(spans, axis=1), size)
    assert np.allclose((spans * np.roll(spans, 1, axis=0)).sum(1), 0)

    # Split rear rail face at the existing rib vertices. Leave the far crop open.
    def path(a, b):
        zs = edge[(edge[:, 2] > min(a[2], b[2])) & (edge[:, 2] < max(a[2], b[2])), 2]
        if a[2] > b[2]:
            zs = zs[::-1]
        r = np.r_[a[2], zs, b[2]]
        return a[None] + ((r - a[2]) / (b[2] - a[2]))[:, None] * (b - a)[None]

    rear = path(end[3], end[0])
    rear[:, 1] = boundary(rear[:, 2])
    rear[:, 0] = (
        end[3, 0]
        + (rear[:, 1] - end[3, 1]) * t[2]
        + (rear[:, 2] - end[3, 2] - (rear[:, 1] - end[3, 1]) * t[3])
        * (end[0, 0] - end[3, 0] - (end[0, 1] - end[3, 1]) * t[2])
        / (end[0, 2] - end[3, 2] - (end[0, 1] - end[3, 1]) * t[3])
    )
    back = grid(
        np.stack(
            [
                first[3]
                + np.linspace(0, 1, len(rear))[:, None] * (first[0] - first[3]),
                rear,
            ],
            axis=1,
        )
    )
    faces = grid(np.stack([first, end])[:, [0, 1, 2, 3]])
    tube = tm.util.concatenate([back, faces])
    tube.merge_vertices()
    tube.fix_normals()
    assert tube.body_count == 1 and tube.is_winding_consistent

    # Same Y and Z at the outer seam as the upright. Split the mitred
    # end between the back and the front where it meets the upright.
    def seam(z):
        return np.c_[np.interp(z, edge[:, 2], edge[:, 0]), boundary(z), z]

    mid = seam(rear[:, 2])
    cap_inner = grid(np.stack([rear, mid], axis=1))
    # A fan across the exposed stub to follow every intervening rib vertex.
    loop = np.vstack([mid, end[1], end[2]])
    center = loop.mean(0)
    ids = np.arange(len(loop))
    cap_front = tm.Trimesh(
        np.vstack([loop, center]),
        np.c_[ids, np.roll(ids, -1), np.full(len(ids), len(ids))],
        process=False,
    )
    # The tilted top and bottom corners reach slightly different Z stations.
    # Close the two short transitions from the upright to the outer corners.
    ends = tm.Trimesh(
        np.vstack([end[0], mid[-1], end[1], end[2], mid[0], end[3]]),
        [[0, 1, 2], [3, 4, 5]],
        process=False,
    )
    join = tm.util.concatenate([cap_inner, cap_front, ends])
    join.merge_vertices()
    join.fix_normals()
    assert join.euler_number == 1 and join.body_count == 1
    # Subdivide the two touched upright triangles at the exact joint stations.
    for point in [mid[0], mid[-1]]:
        j = int(np.searchsorted(edge[:, 2], point[2])) - 1
        idx = 2 * j
        old = rib.faces.copy()
        hit = np.where((old[:, 0] == idx) & (old[:, 2] == idx + 2))[0]
        assert len(hit) == 1
        new = len(rib.vertices)
        rib.vertices = np.vstack(
            [rib.vertices, point[[0, 2, 1]] * [0.001, 0.001, -0.001]]
        )
        old[hit[0]] = [idx, idx + 1, new]
        rib.faces = np.vstack([old, [new, idx + 1, idx + 2]])
    # Sheet plane parallel to the narrow scanned strip, meeting the top rear corner.
    zz = np.r_[end[0, 2], edge[edge[:, 2] > end[0, 2], 2]]
    right = seam(zz)
    u = np.array([0.0, 1.0])
    yy = 46 + (right[:, 1, None] - 46) * u
    heights = zz[:, None] + (yy - right[:, 1, None]) * t[3] * np.clip(
        1 - (zz[:, None] - zz[0]) / 30, 0, 1
    )
    xx = end[0, 0] + fit.x[2] * (heights - end[0, 2]) + fit.x[1] * (yy - end[0, 1])
    pts = np.stack([xx, yy, heights], axis=2)
    pts[0] = first[0] + u[:, None] * (end[0] - first[0])
    # Use the same segment subdivision on the top of the tube and sheet.
    skin = grid(pts)
    rim = grid(np.stack([right, pts[:, -1]], axis=1))
    print("tube section, center span", size, np.linalg.norm((end - first).mean(0)))
    out = {
        "GreenSheet": skin,
        "GreenTube": tube,
        "GreenLip": rim,
        "GreenJoin": join,
    }
    for name, m in out.items():
        assert m.area_faces.min() > 1e-7
        m.vertices = m.vertices[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
    return out
