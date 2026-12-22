import sys

sys.path.insert(0, "../wall-study")
from crop import *

g = np.load(root / "Footwell study 11/source/study11/grid.npz")
w = g["W"][-1, 89:]
b = g["B"][-1]
q = np.load("/tmp/wallcrop.npy")
x, y, z, n, m, l = q.T
