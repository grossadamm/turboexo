import numpy as np
from pathlib import Path

root = Path.home() / "Documents/TurboExo-scans-2026-12-18"
a = np.load(
    Path.home()
    / "Documents/TurboExo-work-2026-12-18/scan-handoff/exhaust16/hardware.npz"
)
O, G = a["O"], a["G"]
if __name__ == "__main__":
    b = root / "Aligned points.ply"
    p = np.memmap(
        b, "<f4", "r", offset=b.open("rb").read(300).index(b"end_header\n") + 11
    ).reshape(-1, 6)
    out = []
    for i in range(0, len(p), 500000):
        w = p[i : i + 500000]
        xyz = (w[:, :3] - O) @ G
        k = ((xyz > [100, 140, -460]) & (xyz < [420, 530, 0])).all(1)
        out.append(np.c_[xyz[k], w[k, 3:] @ G])
    q = np.vstack(out)
    print(q.shape)
    np.save("/tmp/wallcrop.npy", q)
