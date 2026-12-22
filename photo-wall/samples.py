import numpy as np

x, y, z, n, m, l = np.load("/tmp/shieldall.npy").T
for t in range(330, 531, 20):
    k = (abs(x - t) < 3) & (l > 0.7) & (z > -65)
    print(
        t,
        [
            round(float(np.median(z[k & (abs(y - i) < 4)])), 1)
            if (k & (abs(y - i) < 4)).sum() > 10
            else None
            for i in range(350, 511, 20)
        ],
    )
