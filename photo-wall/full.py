from views import *
from crop import root

b = root / "Aligned points.ply"
a = np.memmap(
    b, "<f4", "r", offset=b.open("rb").read(300).index(b"end_header\n") + 11
).reshape(-1, 6)
out = []
for part in np.array_split(a, 90):
    v = (part[:, :3] - O) @ G
    k = ((v > [245, 310, -300]) & (v < [590, 515, 20])).all(1)
    out.append(np.c_[v[k], part[k, 3:] @ G])
q = np.vstack(out)
np.save("/tmp/shieldall.npy", q)
print(q.shape)
