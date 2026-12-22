from rail import *
from scipy.optimize import least_squares

q = np.load("/tmp/railscan.npy")
k = (q[:, 0] > 230) & (q[:, 0] < 245) & (q[:, 2] < -160) & (q[:, 2] > -207)
x, y, z = q[k, :3].T
fit = least_squares(
    lambda t: t[0] + t[1] * (y - 150) + t[2] * (z + 190) - x,
    [236, -0.017, 0.12],
    loss="soft_l1",
    f_scale=0.18,
)
print(len(x), fit.x, np.percentile(abs(fit.fun), [50, 95]))
samples = np.array([90.0, 125.0, 160.0])


def corners(t, size, ys=samples):
    X, Z, dx, dz, tilt = t
    axis = np.array([dx, 1, dz])
    axis /= np.linalg.norm(axis)
    up = np.array([tilt, 0, 1])
    up -= axis * (axis @ up)
    up /= np.linalg.norm(up)
    fw = np.cross(axis, up)
    vec = np.array([dx, 1, dz])

    def line(org):
        return org + (ys - 150 - org[1])[:, None] * vec

    zero = np.array([X, 0, Z])
    return np.array(
        [
            line(o) + [0, 150, 0]
            for o in [zero, zero + size * fw, zero + size * (fw - up), zero - size * up]
        ]
    )


def residual(t, size):
    lines = corners(t, size)
    result = []
    for edge, trace in zip(lines, traces):
        for cam, (u, v, r, s) in zip(cameras, trace):
            uv = cam[1](edge)
            slope = (s - v) / (r - u)
            result.extend((uv[:, 1] - v - slope * (uv[:, 0] - u)) / np.hypot(1, slope))
    return np.array(result).reshape(3, 3, -1)


def trial(size, omit=-1):
    def objective(t):
        X, Z, dx, dz, tilt = t
        e = residual(t, size)
        if omit >= 0:
            e = np.delete(e, omit, axis=1)
        return np.r_[
            e.ravel() / 5,
            (X - fit.x[0] - fit.x[2] * (Z + 190)) / 3,
            (dx - fit.x[1]) / 0.03,
            dz / 0.045,
            (tilt - 0.115) / 0.06,
        ]

    t = least_squares(objective, [235, -202, -0.017, 0, 0.115], loss="linear").x
    return t, residual(t, size)


choices = [12.7, 15, 15.875, 16, 19.05, 20, 22.225, 25, 25.4, 30, 31.75]


def comparisons():
    import csv

    with open("Sizes.csv", "w") as out:
        writer = csv.writer(out)
        writer.writerow(
            [
                "outside_mm",
                "fit_rms_px",
                "holdout_3077_px",
                "holdout_3076_px",
                "holdout_3078_px",
            ]
        )
        for size in choices:
            t, r = trial(size)
            writer.writerow(
                [
                    size,
                    round(float(np.sqrt(np.mean(r * r))), 3),
                    *[
                        round(float(np.sqrt(np.mean(trial(size, i)[1][:, i] ** 2))), 3)
                        for i in range(3)
                    ],
                ]
            )


if __name__ == "__main__":
    comparisons()
