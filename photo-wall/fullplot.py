from views import *
import matplotlib.pyplot as plt

x, y, z, n, m, l = np.load("/tmp/shieldall.npy").T
fig, axs = plt.subplots(2, 3, figsize=(12, 7))
for ax, t in zip(axs.flat, [300, 335, 370, 409, 450, 500]):
    k = (abs(x - t) < 6) & (y > 315)
    ax.scatter(y[k], z[k], s=0.1, c=m[k], cmap="coolwarm", vmin=-1, vmax=1)
    ax.set(xlim=(315, 515), ylim=(-245, 20), title=t)
plt.tight_layout()
plt.savefig("/tmp/sh.png")
