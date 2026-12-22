from views import *
from crop import root

b = root / "Engine study 06/Engine points.ply"
a = np.memmap(
    b, "<f4", "r", offset=b.open("rb").read(300).index(b"end_header\n") + 11
).reshape(-1, 6)
out = []
for part in np.array_split(a, 20):
    v = (part[:, :3] - O) @ G
    k = ((v > [210, 160, -350]) & (v < [590, 515, 20])).all(1)
    out.append(np.c_[v[k], part[k, 3:] @ G])
q = np.vstack(out)
np.save("/tmp/shield.npy", q)
print(q.shape)
