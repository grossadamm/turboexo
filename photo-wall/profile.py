import numpy as np

x, y, z, n, m, l = np.load("/tmp/shieldall.npy").T
for t in range(300, 551, 20):
    k = (abs(x - t) < 5) & (m < -0.6) & (y > 325)
    print(
        t,
        " ".join(
            str(i) + "/" + str(round(np.median(y[k & (abs(z - i) < 5)]), 1))
            for i in range(-200, -15, 10)
            if (k & (abs(z - i) < 5)).sum() > 10
        ),
    )
