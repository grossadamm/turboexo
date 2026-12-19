import numpy as np
from scipy.optimize import least_squares
from pathlib import Path

xyz = np.load(
    Path.home()
    / "Documents/TurboExo-work-2026-12-18/scan-handoff/exhaust16/hardware.npz"
)["xyz"]


def fit(o, d, lo, hi, rad):
    d = np.array(d)
    d = d / np.linalg.norm(d)
    u = np.cross([1, 0, 0], d)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    p = (xyz - o) @ np.stack([u, v, d]).T
    r = np.linalg.norm(p[:, :2], axis=1)
    mask = (p[:, 2] > lo) & (p[:, 2] < hi) & (abs(r - rad) < 2)
    q = p[mask, :2]

    def err(t, q):
        a = t[2] + np.arange(6) * np.pi / 3
        return ((q - t[:2]) @ np.array([np.cos(a), np.sin(a)])).max(1) - t[3]

    def solve(q):
        return min(
            [
                least_squares(
                    err, [0, 0, i, rad], args=(q,), loss="soft_l1", f_scale=0.1
                )
                for i in [0, 0.25, 0.5, 0.75]
            ],
            key=lambda x: x.cost,
        ).x

    k = np.arange(len(q)) % 5 != 0
    t = solve(q[k])
    a = t[2] + np.arange(6) * np.pi / 3
    print(
        len(q),
        t,
        np.percentile(abs(err(t, q[~k])), [50, 95]),
        np.bincount(((q - t[:2]) @ np.array([np.cos(a), np.sin(a)])).argmax(1)),
    )
    return t, u, v, d


if __name__ == "__main__":
    fit([354.461, 249, -186.865], [-0.032, 1, -0.343], 11, 17, 11)
    fit([439.945, 277.982, -120], [0.212, 0.063, 1], -26, -20, 6.5)
