from views import *

cams = []
for id, v in obs.items():
    a, h = solve(list(v), list(v.values()))
    R = cv2.Rodrigues(a[:3])[0]
    cams.append((a, h, R, -R.T @ a[3:6]))


def tri(u, v):
    rays = []
    for (a, h, R, c), pt in zip(cams, [u, v]):
        rays.append(R.T @ np.r_[(np.array(pt) - [450, 337.5]) / a[6], 1])
    c, d = [c[-1] for c in cams]
    t = np.linalg.lstsq(np.stack([rays[0], -rays[1]], 1), d - c, rcond=None)[0]
    a, b = c + t[0] * rays[0], d + t[1] * rays[1]
    return (a + b) / 2, np.linalg.norm(a - b)


if __name__ == "__main__":
    for u, v in [
        ([406, 194], [383, 90]),
        ([635, 248], [571, 209]),
        ([739, 383], [619, 371]),
        ([888, 502], [703, 531]),
        ([340, 153], [319, 30]),
        ([491, 67], [491, -10]),
        ([384, 251], [345, 141]),
        ([340, 214], [312, 94]),
        ([512, 184], [493, 109]),
        ([403, 311], [334, 212]),
    ]:
        p0, gap = tri(u, v)
        print(u, p0.round(2), round(gap, 2))
