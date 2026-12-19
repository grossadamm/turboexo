import numpy as np, matplotlib.pyplot as plt
from pathlib import Path

g = np.load(
    Path.home()
    / "Documents/TurboExo-scans-2026-12-18/Footwell study 11/source/study11/grid.npz"
)
w = g["W"][-1, 89:]
b = g["B"][-1]
print(w[::5].round(1), b[::15].round(1))
x, y, z, n, m, l = np.load("/tmp/wallcrop.npy").T
fig, axs = plt.subplots(4, 2, figsize=(13, 10))
for ax, t in zip(axs.flat, [-330, -318, -300, -285, -265, -245, -225, -205]):
    k = (abs(z - t) < 5) & (x > 180) & (x < 280) & (y < 450) & (y > 195)
    ax.scatter(y[k], x[k], s=0.15, c=n[k], cmap="coolwarm", vmin=-1, vmax=1)
    ax.set(xlim=(190, 450), ylim=(180, 275))
    ax.set_title(t)
    ax.axvline(np.interp(t, w[:, 2], w[:, 1]), color="g", alpha=0.5)
plt.tight_layout()
plt.savefig("/tmp/cock.png")
