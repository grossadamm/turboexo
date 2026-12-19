from markers import O, G, np, Path

b = Path.home() / "Documents/TurboExo-scans-2026-12-18/Aligned points.ply"
p = np.memmap(
    b, "<f4", "r", offset=b.open("rb").read(300).index(b"end_header\n") + 11
).reshape(-1, 6)
out = []
for i in range(0, len(p), 500000):
    w = p[i : i + 500000]
    xyz = (w[:, :3] - O) @ G
    k = ((xyz > [180, 30, -300]) & (xyz < [320, 210, -80])).all(1)
    out.append(np.c_[xyz[k], w[k, 3:] @ G])
np.save("/tmp/railscan.npy", np.vstack(out))
