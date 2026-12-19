import numpy as np, cv2, sys
from pathlib import Path

sys.path.insert(0, "../wall-study")
from crop import O, G

P = Path.home() / "Documents/TurboExo-RevoScan6/Projects"
f = next(P.glob("616*/marker_framework.mkf"))
m = np.fromfile(f, dtype="<f8", offset=8).reshape(-1, 13)
p = (m[:, :3] - O) @ G
n = m[:, 3:6] @ G
if __name__ == "__main__":
    for i in np.where(((p > [150, 120, -335]) & (p < [550, 520, 50])).all(1))[0]:
        print(i, p[i].round(1), n[i].round(1))
