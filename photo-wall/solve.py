from markers import *
from scipy.optimize import least_squares


def solve(ids, uv, world=p, report=True):
    pts = world[ids]

    def K(f):
        return np.array([[f, 0, 450], [0, f, 337.5], [0, 0, 1.0]])

    r, t = cv2.solvePnP(pts, np.float64(uv), K(660), None, flags=cv2.SOLVEPNP_SQPNP)[1:]

    def proj(x, p):
        return cv2.projectPoints(p, x[:3], x[3:6], K(x[6]), None)[0].reshape(-1, 2)

    a = least_squares(
        lambda x: (proj(x, pts) - uv).ravel(),
        np.r_[r.ravel(), t.ravel(), 660],
        loss="soft_l1",
        f_scale=2,
    ).x
    if report:
        print(
            "fit",
            a[6],
            -cv2.Rodrigues(a[:3])[0].T @ a[3:6],
            np.linalg.norm(proj(a, pts) - uv, axis=1).round(2),
        )
    return a, lambda p: proj(a, p)
