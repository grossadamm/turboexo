from match import *
from scipy.optimize import least_squares


def camera(points, uv, report=True):
    a, h = solve(np.arange(len(uv)), uv, np.float64(points), report=report)
    R = cv2.Rodrigues(a[:3])[0]
    return a, h, R, -R.T @ a[3:6]


c76 = camera(
    p[[234, 149, 148, 150, 141, 179, 235, 233]],
    [
        [416, 31],
        [600, 63],
        [804, 106],
        [725, 311],
        [528, 441],
        [301, 483],
        [727, 630],
        [255, 22],
    ],
)


def ray(cam, uv):
    a, h, R, c = cam
    return R.T @ np.r_[(np.asarray(uv) - [450, 337.5]) / a[6], 1]


def intersect(cam, uv, x0, slope=0.122):
    d = ray(cam, uv)
    c = cam[3]
    norm = np.array([1, 0, -slope])
    return c + d * ((x0 + 120 * slope - c @ norm) / (d @ norm))


def project(a, pts):
    return cv2.projectPoints(
        np.float64(pts),
        a[:3],
        a[3:6],
        np.array([[a[6], 0, 450], [0, a[6], 337.5], [0, 0, 1.0]]),
        None,
    )[0].reshape(-1, 2)


# Two framework markers, then three additional targets and the edge of the foil.
direct = p[[150, 141]]
u77 = np.array(
    [[755, 264], [212, 354], [544, 129], [301, 138], [427, 432], [686, 497], [588, 327]]
)
u81 = np.array([[235, 92], [119, 180], [229, 284], [406, 194], [340, 153]])
u76 = np.array([[548, 265], [413, 301], [484, 426], [673, 425], [620, 358]])
start = np.array(
    [intersect(cams[0], u, x) for u, x in zip(u81, [237.44, 254, 254, 277, 277])]
)
a = camera(np.vstack([direct, start]), u77, False)[0]


def err(t):
    pt = t[7:].reshape(-1, 3)
    depth = pt[:, 0] - 0.122 * (pt[:, 2] + 120)
    return np.r_[
        (project(t[:7], np.vstack([direct, pt])) - u77).ravel(),
        (cams[0][1](pt) - u81).ravel() * 1.6,
        (c76[1](pt) - u76).ravel(),
        (depth[0] - 237.44) * 3,
        (depth[3] - 277) * 2,
        (depth[4] - 277) * 2,
        (depth[1] - depth[2]) * 0.4,
    ]


opt = least_squares(err, np.r_[a, start.ravel()], loss="soft_l1", f_scale=2)
a = opt.x[:7]
R = cv2.Rodrigues(a[:3])[0]
c77 = (a, lambda pts: project(a, pts), R, -R.T @ a[3:6])
marks = opt.x[7:].reshape(-1, 3)


def folded_panel():
    import trimesh as tm

    panel = np.load("../flex-wall/panel.npz")["points"]
    edge = panel[(panel[:, 0, 2] >= -256) & (panel[:, 0, 2] <= -78), 0]
    depth = marks[1:3, 0]
    zmark = marks[1:3, 2]
    slope = np.diff(depth)[0] / np.diff(zmark)[0]
    intercept = depth[0] - slope * (zmark[0] + 120)
    rows = []
    for end in edge:
        z = end[2]
        x = intercept + slope * (z + 120)

        # Intersect traced front crease with the estimated front face at each height.
        def error(y):
            u, v = c77[1]([[x, float(y[0]), z]])[0]
            return u - 280 - 0.38 * v

        y = least_squares(error, [180]).x[0]
        # The strip narrows into its photographed lower end.
        width = np.interp(z, [-256, -232, -190, -125, -78], [16, 21, 26, 31, 33])
        a = np.array([x, y - width, z])
        b = np.array([x, y, z])
        # Near the lower end the visible fold projects past the inside edge.
        # Join to the inside model without treating the hidden turn as measured.
        rear = np.array([max(end[0] + 1, 237.44 + 0.122 * (z + 120)), y + 1.5, z])
        rows.append(np.array([a, b, rear, end]))
    rows = np.array(rows)

    def strip(start, stop):
        r = rows[:, start : stop + 1]
        w = r.shape[1]
        i = np.arange(r.size // 3).reshape(-1, w)[:-1, :-1].ravel()
        f = np.vstack([np.c_[i, i + 1, i + w], np.c_[i + 1, i + w + 1, i + w]])
        mesh = tm.Trimesh(r.reshape(-1, 3), f, process=False)
        assert mesh.is_winding_consistent and mesh.area_faces.min() > 0
        mesh.vertices = mesh.vertices[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
        return mesh

    print("front X at Z -120, slope, step", intercept, slope, intercept - 237.44)
    print("3077 fit pixels", np.linalg.norm(err(opt.x)[:14].reshape(-1, 2), axis=1))
    print("edge seam", np.max(np.abs(rows[:, -1] - edge)))
    return {
        "GreenFace": strip(0, 1),
        "GreenFold": strip(1, 2),
        "GreenReturn": strip(2, 3),
    }
