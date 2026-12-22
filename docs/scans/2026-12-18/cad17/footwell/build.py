"""CAD study 17 / footwell: editable vehicle-mm STEP surfaces from the archived Study 11 + 15 fits.

Run:  ../.venv/bin/python build.py        (from this folder)

Vehicle mm: p = (scanner_mm - O) @ G with O, G from Master assembly 15/Source/base11.py.
X forward, Y toward the driver side, Z up.

Tiers
  fit       parametric surface or datum fitted to scan points
  measured  position taken directly from scan support (coverage edge, bore with observed wall, rim centre)
  inferred  no scan support (gap infill, occluded plate areas, predicted fourth bore)
"""
import json, sys
from pathlib import Path
import numpy as np, trimesh as tm
from scipy import ndimage as nd
from scipy.interpolate import BSpline
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import cadquery as cq
from OCP.Geom import Geom_BSplineSurface
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array1OfReal, TColStd_Array1OfInteger
from OCP.gp import gp_Pnt, gp_Pnt2d
from OCP.GCE2d import GCE2d_MakeSegment
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire,
                                BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeVertex)
from OCP.BRepLib import BRepLib
from OCP.ShapeFix import ShapeFix_Face

here = Path(__file__).resolve().parent
root = here.parents[1]
sys.path.insert(0, str(root / 'Master assembly 15/Source'))
from base11 import O, G                      # scanner mm -> vehicle mm definition
S11, S15 = root / 'Footwell study 11', root / 'Footwell study 15'
veh = lambda v: (np.asarray(v, float) - O) @ G
assert np.abs(G.T @ G - np.eye(3)).max() < 1e-8      # base11's Y is rounded to 8 digits: 2.4e-9 off orthonormal

lines, report, parts = [], {}, {'fit': [], 'base': [], 'inferred': []}


def add_line(name, pts, tier):
    lines.append(dict(name=name, points=np.round(np.asarray(pts, float), 3).tolist(), tier=tier))


# ---------------------------------------------------------------- generic helpers
def bspline_surface(func, pk, qk, xyz):
    """Cubic tensor B-spline for y = func(P, Q) with breakpoints pk, qk. xyz(p, q, y) must be linear."""
    def basis(k):
        t = np.r_[[k[0]] * 3, k, [k[-1]] * 3]
        s = np.linspace(k[0], k[-1], max(40, 6 * len(k)))
        return t, s, BSpline.design_matrix(s, t, 3).toarray(), np.array([t[i + 1:i + 4].mean() for i in range(len(t) - 4)])
    tu, su, Bu, gu = basis(pk); tv, sv, Bv, gv = basis(qk)
    F = func(*np.meshgrid(su, sv, indexing='ij'))
    C = np.linalg.lstsq(Bv, np.linalg.lstsq(Bu, F, rcond=None)[0].T, rcond=None)[0].T
    poles = TColgp_Array2OfPnt(1, len(gu), 1, len(gv))
    for i, a in enumerate(gu):
        for j, b in enumerate(gv):
            poles.SetValue(i + 1, j + 1, gp_Pnt(*map(float, xyz(a, b, C[i, j]))))
    def knots(k):
        a = TColStd_Array1OfReal(1, len(k)); m = TColStd_Array1OfInteger(1, len(k))
        for i, v in enumerate(k):
            a.SetValue(i + 1, float(v)); m.SetValue(i + 1, 4 if i in (0, len(k) - 1) else 1)
        return a, m
    (uk, um), (vk, vm) = knots(pk), knots(qk)
    surf = Geom_BSplineSurface(poles, uk, vk, um, vm, 3, 3)
    def ev(P, Q):
        P = np.clip(np.ravel(P), pk[0], pk[-1]); Q = np.clip(np.ravel(Q), qk[0], qk[-1])
        return np.asarray((BSpline.design_matrix(P, tu, 3) @ C) * BSpline.design_matrix(Q, tv, 3).toarray()).sum(1)
    return surf, ev, (len(gu), len(gv))


def cell_mask(i, j, faces, shape):
    """Grid cells that have both of their triangles in the mesh."""
    ci, cj = i[faces].min(1), j[faces].min(1)
    cnt = np.zeros(shape, int); np.add.at(cnt, (ci, cj), 1)
    return cnt == 2, int((cnt == 1).sum())


def depinch(m):
    """Drop one cell at every diagonal-only contact so each boundary loop is simple."""
    m = m.copy(); n = 0
    while True:
        a, b, c, d = m[:-1, :-1], m[1:, :-1], m[:-1, 1:], m[1:, 1:]
        d1 = a & d & ~b & ~c; d2 = b & c & ~a & ~d
        if not (d1.any() or d2.any()): return m, n
        n += int(d1.sum() + d2.sum())
        m[:-1, :-1][d1] = False; m[1:, :-1][d2] = False


def area2(p):
    return float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


def rdp(p, tol):
    keep = np.zeros(len(p), bool); keep[[0, -1]] = True; stack = [(0, len(p) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; n = np.hypot(*d); r = p[a + 1:b] - p[a]
        dist = np.abs(r[:, 0] * d[1] - r[:, 1] * d[0]) / n if n > 0 else np.hypot(r[:, 0], r[:, 1])
        k = int(dist.argmax())
        if dist[k] > tol:
            keep[a + 1 + k] = True; stack += [(a, a + 1 + k), (a + 1 + k, b)]
    return p[keep]


def simplify(p, tol):
    p = np.asarray(p, float)
    v1, v2 = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
    p = p[np.abs(v1[:, 0] * v2[:, 1] - v1[:, 1] * v2[:, 0]) > 1e-9]
    if len(p) <= 8 or tol <= 0: return p
    b = int(np.hypot(*(p - p[0]).T).argmax())
    s = np.vstack([rdp(p[:b + 1], tol)[:-1], rdp(np.vstack([p[b:], p[:1]]), tol)[:-1]])
    return s if len(s) >= 4 and abs(area2(s) - area2(p)) < .25 * abs(area2(p)) else p


def trace(mask):
    """Boundary loops of a de-pinched cell mask, in node indices. Outer loops are CCW, holes CW."""
    lab, _ = nd.label(mask); M = np.pad(mask, 1); nxt = {}
    for i, j in zip(*np.nonzero(mask)):
        l = lab[i, j]
        if not M[i + 1, j]: nxt[(i, j)] = ((i + 1, j), l)
        if not M[i + 2, j + 1]: nxt[(i + 1, j)] = ((i + 1, j + 1), l)
        if not M[i + 1, j + 2]: nxt[(i + 1, j + 1)] = ((i, j + 1), l)
        if not M[i, j + 1]: nxt[(i, j + 1)] = ((i, j), l)
    comps = {}
    while nxt:
        s = next(iter(nxt)); loop = [s]; n, l = nxt.pop(s)
        while n != s:
            loop.append(n); n, _ = nxt.pop(n)
        comps.setdefault(l, []).append(np.array(loop, float))
    return comps


def trimmed(surf, mask, uv, tol):
    """Faces on surf bounded by the mask loops. Returns faces and (loop_uv, is_outer) for lines.json."""
    faces, loops, retried = [], [], 0
    def wire(pts):
        vs = [BRepBuilderAPI_MakeVertex(surf.Value(*map(float, p))).Vertex() for p in pts]
        mw = BRepBuilderAPI_MakeWire()
        for k in range(len(pts)):
            a, b = pts[k], pts[(k + 1) % len(pts)]
            seg = GCE2d_MakeSegment(gp_Pnt2d(*map(float, a)), gp_Pnt2d(*map(float, b))).Value()
            e = BRepBuilderAPI_MakeEdge(seg, surf, vs[k], vs[(k + 1) % len(pts)]).Edge()
            BRepLib.BuildCurves3d_s(e); mw.Add(e)
        assert mw.IsDone(); return mw.Wire()
    def build(ls):
        mf = BRepBuilderAPI_MakeFace(surf, wire(ls[0]), True)
        for h in ls[1:]: mf.Add(wire(h))
        fx = ShapeFix_Face(mf.Face()); fx.Perform(); return cq.Face(fx.Face())
    for l, raw in sorted(trace(mask).items()):
        raw.sort(key=lambda p: -area2(p)); assert area2(raw[0]) > 0 and all(area2(h) < 0 for h in raw[1:])
        for t in (tol, 0):
            ls = [uv(simplify(p, t)) for p in raw]; f = build(ls)
            if f.isValid(): break
            retried += 1
        assert f.isValid()
        faces.append(f); loops += [(p, k == 0) for k, p in enumerate(ls)]
    return faces, loops, retried


def loops_out(name, loops, to3, tier):
    no = nh = 0
    for p, outer in loops:
        no, nh = no + outer, nh + (not outer)
        add_line('%s %s %03d' % (name, 'coverage edge' if outer else 'coverage hole', no if outer else nh),
                 to3(np.vstack([p, p[:1]])), tier)
    return no, nh


def runs(name, P, Q, to3, grid, masks):
    """Split a parameter-space curve into runs by the cell mask it lies on."""
    (p0, dp), (q0, dq) = grid
    i, j = np.floor((P - p0) / dp).astype(int), np.floor((Q - q0) / dq).astype(int)
    for tier, m in masks:
        ok = (i >= 0) & (j >= 0) & (i < m.shape[0]) & (j < m.shape[1]); on = np.zeros(len(P), bool); on[ok] = m[i[ok], j[ok]]
        lab, n = nd.label(on)
        for k in range(1, n + 1):
            s = np.nonzero(lab == k)[0]
            if len(s) >= 4: add_line('%s %s %02d' % (name, tier, k), to3(P[s], Q[s]), tier)


def normal_dist(f, x, y, z):
    h = .01; fx = (f(x + h, z) - f(x - h, z)) / (2 * h); fz = (f(x, z + h) - f(x, z - h)) / (2 * h)
    return np.abs(y - f(x, z)) / np.sqrt(1 + fx ** 2 + fz ** 2)


def pct(a): return [round(float(v), 4) for v in np.percentile(a, [50, 95, 99])]


def grid_idx(v, p0, dp):
    i = np.rint((v - p0) / dp).astype(int); return i, float(np.abs((v - p0) / dp - i).max() * dp)


# ---------------------------------------------------------------- Study 15 archived fits
fit = np.load(S15 / 'source/foot15/fit.npz'); w = fit['w']
q = np.load(S15 / 'source/foot15/q.npy').astype(float); x, y, z, na, nb, nc = q.T      # already vehicle mm + normals
held = np.arange(len(q)) % 5 == 0


def wall(x, z):
    X = (x + 160) / 150; Z = (z + 425) / 100
    return np.stack([X, Z, X * 0 + 1, X ** 2, X * Z, Z ** 2, X ** 3, X ** 2 * Z, X * Z ** 2, Z ** 3], -1) @ w


# ---- outer panel: one bicubic patch, exact for the archived cubic
mesh = tm.load(S15 / 'Outer panel.ply', process=False); mv = veh(mesh.vertices)
infill = tm.load(S15 / 'Panel infill.ply', process=False); iv = veh(infill.vertices)
X0, Z0, D = -370., -550., 1.5; shape = (291, 161)
i, ei = grid_idx(mv[:, 0], X0, D); j, ej = grid_idx(mv[:, 2], Z0, D)
sup, half = cell_mask(i, j, mesh.faces, shape); sup, pin = depinch(sup)
ii, _ = grid_idx(iv[:, 0], X0, D); jj, _ = grid_idx(iv[:, 2], Z0, D)
inf, ihalf = cell_mask(ii, jj, infill.faces, shape); inf, ipin = depinch(inf & ~sup)
both = np.nonzero(sup | inf)
pk = np.array([X0 + D * both[0].min(), X0 + D * (both[0].max() + 1)]); qk = np.array([Z0 + D * both[1].min(), Z0 + D * (both[1].max() + 1)])
surf, ev, npoles = bspline_surface(wall, pk, qk, lambda p, q_, y_: (p, y_, q_))
uv = lambda n: n * D + [X0, Z0]
to3 = lambda p, q_=None: (lambda P, Q: np.c_[P, wall(P, Q), Q])(*(p.T if q_ is None else (p, q_)))
faces, loops, rt = trimmed(surf, sup, uv, .75)
ifaces, iloops, irt = trimmed(surf, inf, uv, .75)
parts['fit'].append(('OuterPanel_supported_fit', faces)); parts['inferred'].append(('OuterPanel_gap_infill_inferred', ifaces))
parts['base'].append(('OuterPanel_base_patch_fit_extrapolated', [cq.Face(BRepBuilderAPI_MakeFace(surf, 1e-6).Face())]))
no, nh = loops_out('Outer panel', loops, to3, 'measured'); ino, inh = loops_out('Outer panel infill', iloops, to3, 'inferred')
grid = ((X0, D), (Z0, D))
for zz in (-500, -450, -400, -350):
    P = np.arange(pk[0], pk[1], 1.5) + .75; runs('Outer panel section Z%d' % zz, P, P * 0 + zz + .01, to3, grid, [('fit', sup), ('inferred', inf)])
for xx in (-300, -200, -100, 0):
    Q = np.arange(qk[0], qk[1], 1.5) + .75; runs('Outer panel section X%d' % xx, Q * 0 + xx + .01, Q, to3, grid, [('fit', sup), ('inferred', inf)])
rng = np.random.default_rng(17); rp = rng.uniform(pk[0], pk[1], 4000); rq = rng.uniform(qk[0], qk[1], 4000)
occ = np.array([[(lambda g: (g.X(), g.Y(), g.Z()))(surf.Value(float(a), float(b)))] for a, b in zip(rp[:300], rq[:300])])[:, 0]
k = (x > -368) & (x < 63) & (nb < -.5) & (z < -328) & (z > -536) & (np.abs(y - wall(x, z)) < 1.5) & held
ci, cj = np.floor((x[k] - X0) / D).astype(int), np.floor((z[k] - Z0) / D).astype(int)
nd_ = normal_dist(wall, x[k], y[k], z[k])
report['outer_panel'] = dict(
    domain_x=pk.tolist(), domain_z=qk.tolist(), poles=npoles,
    step_vs_archived_cubic_max_mm=float(np.abs(ev(rp, rq) - wall(rp, rq)).max()),
    occ_eval_vs_cubic_max_mm=float(np.abs(occ - np.c_[rp[:300], wall(rp[:300], rq[:300]), rq[:300]]).max()),
    ply_vertex_vs_surface_max_mm=float(np.abs(mv[:, 1] - wall(mv[:, 0], mv[:, 2])).max()), grid_snap_max_mm=max(ei, ej),
    heldout_n=int(k.sum()), heldout_normal_dist_p50_p95_p99=pct(nd_),
    heldout_on_supported_face_n=int(sup[ci, cj].sum()), heldout_on_supported_face_p50_p95_p99=pct(nd_[sup[ci, cj]]),
    faces=len(faces), outer_loops=no, hole_loops=nh, face_area_mm2=sum(f.Area() for f in faces), archived_mesh_area_mm2=float(mesh.area),
    half_cells_dropped=half, pinch_cells_dropped=pin, unsimplified_retries=rt,
    infill_faces=len(ifaces), infill_area_mm2=sum(f.Area() for f in ifaces), archived_infill_area_mm2=float(infill.area),
    infill_half_cells_dropped=ihalf, infill_pinch_cells_dropped=ipin)

# ---- diagonal strip: offset from the wall with a rounded edge (brace.py), refit to recover full-precision coefficients
d = y - wall(x, z); u = (x + .84 * z + 492) / 1.306
def brace(u, z, c):
    t = (z + 425) / 100; e = np.maximum(0, u - c[4] - c[5] * t)
    return c[0] + c[1] * t + c[2] * t * t + c[3] * u + c[6] * e ** 2
kb = (u > -20) & (u < 11) & (z < -315) & (z > -529) & (d > -37) & (d < -30); m = kb & ~held
c2 = least_squares(lambda c: brace(u[m], z[m], c) - d[m], [-35, 1, 1, .01, 4, -1, .135], loss='soft_l1', f_scale=.15).x
logged = np.array([-3.48737107e+01, 1.09376201e+00, 6.42500218e-01, 9.38398591e-03, 5.38113417e+00, -7.55259739e-01, 3.69467679e-01])
assert np.allclose(c2, logged, rtol=1e-6), (c2, logged)
diag = lambda U, Zz: wall(1.306 * U - .84 * Zz - 492, Zz) + brace(U, Zz, c2)
diag_xz = lambda X, Zz: wall(X, Zz) + brace((X + .84 * Zz + 492) / 1.306, Zz, c2)
dm = tm.load(S15 / 'Diagonal.ply', process=False); dv = veh(dm.vertices)
U0, DZ0, DD = -20., -529., .75; dshape = (60, 300)
i, ei = grid_idx((dv[:, 0] + .84 * dv[:, 2] + 492) / 1.306, U0, DD); j, ej = grid_idx(dv[:, 2], DZ0, DD)
dsup, dhalf = cell_mask(i, j, dm.faces, dshape); dsup, dpin = depinch(dsup)
nz = np.nonzero(dsup)
ua, ub = U0 + DD * nz[0].min(), U0 + DD * (nz[0].max() + 1); za, zb = DZ0 + DD * nz[1].min(), DZ0 + DD * (nz[1].max() + 1)
pk = np.linspace(ua, ub, int(np.ceil((ub - ua) / .75)) + 1); qk = np.linspace(za, zb, int(np.ceil((zb - za) / 6)) + 1)
dsurf, dev, dpoles = bspline_surface(diag, pk, qk, lambda p, q_, y_: (1.306 * p - .84 * q_ - 492, y_, q_))
duv = lambda n: n * DD + [U0, DZ0]
dto3 = lambda p, q_=None: (lambda P, Q: np.c_[1.306 * P - .84 * Q - 492, diag(P, Q), Q])(*(p.T if q_ is None else (p, q_)))
dfaces, dloops, drt = trimmed(dsurf, dsup, duv, .75)
parts['fit'].append(('Diagonal_supported_fit', dfaces))
parts['base'].append(('Diagonal_base_patch_fit_extrapolated', [cq.Face(BRepBuilderAPI_MakeFace(dsurf, 1e-6).Face())]))
dno, dnh = loops_out('Diagonal', dloops, dto3, 'measured')
Q = np.arange(za, zb, .75) + .375; dgrid = ((U0, DD), (DZ0, DD))
runs('Diagonal rounded edge onset', c2[4] + c2[5] * (Q + 425) / 100, Q, dto3, dgrid, [('fit', dsup)])
runs('Diagonal flat centreline', Q * 0 - 7.5, Q, dto3, dgrid, [('fit', dsup)])
rp = rng.uniform(ua, ub, 20000); rq = rng.uniform(za, zb, 20000)
occ = np.array([(lambda g: (g.X(), g.Y(), g.Z()))(dsurf.Value(float(a), float(b))) for a, b in zip(rp[:300], rq[:300])])
k = kb & (np.abs(brace(u, z, c2) - d) < .75) & held
ci, cj = np.floor((u[k] - U0) / DD).astype(int), np.floor((z[k] - DZ0) / DD).astype(int)
nd_ = normal_dist(diag_xz, x[k], y[k], z[k]); on = dsup[np.clip(ci, 0, 59), np.clip(cj, 0, 299)]
flat = dsup & ((U0 + DD * (np.arange(60)[:, None] + .5)) < c2[4] + c2[5] * ((DZ0 + DD * (np.arange(300)[None] + .5)) + 425) / 100)
report['diagonal'] = dict(
    domain_u=[ua, ub], domain_z=[za, zb], poles=dpoles, refit_coefficients=c2.tolist(), refit_vs_logged_max_rel=float(np.abs(c2 / logged - 1).max()),
    step_vs_archived_function_max_mm=float(np.abs(dev(rp, rq) - diag(rp, rq)).max()),
    step_vs_archived_function_p99_mm=float(np.percentile(np.abs(dev(rp, rq) - diag(rp, rq)), 99)),
    occ_eval_vs_function_max_mm=float(np.abs(occ - dto3(rp[:300], rq[:300])).max()),
    ply_vertex_vs_function_max_mm=float(np.abs(dv[:, 1] - diag_xz(dv[:, 0], dv[:, 2])).max()), grid_snap_max_mm=max(ei, ej),
    heldout_n=int(k.sum()), heldout_normal_dist_p50_p95_p99=pct(nd_), heldout_on_supported_face_n=int(on.sum()),
    heldout_on_supported_face_p50_p95_p99=pct(nd_[on]),
    offset_from_outer_panel_y_mm_flat_part=[float(v) for v in np.percentile(brace(*np.meshgrid(U0 + DD * (np.arange(60) + .5), DZ0 + DD * (np.arange(300) + .5), indexing='ij'), c2)[flat], [0, 50, 100])],
    faces=len(dfaces), outer_loops=dno, hole_loops=dnh, face_area_mm2=sum(f.Area() for f in dfaces), archived_mesh_area_mm2=float(dm.area),
    half_cells_dropped=dhalf, pinch_cells_dropped=dpin, unsimplified_retries=drt)

# ---------------------------------------------------------------- Study 11 heel plate
H = S11 / 'source/heel11'; F = np.load(H / 'fit.npz'); fr = np.load(H / 'frame.npz'); rep = json.load(open(H / 'report.json'))
T, J, half_wh = fr['T'], fr['J'], np.array([float(fr['W']) / 2, float(fr['H']) / 2, 0])
def plate(p):                                  # plate frame (a, b, h) -> vehicle mm, as heel11/build.py to_scanner
    p = np.atleast_2d(np.asarray(p, float))
    loc = F['org'] + np.outer(p[:, 0] + F['circle'][0], F['e1']) + np.outer(p[:, 1] + F['circle'][1], F['e2']) + np.outer(p[:, 2], F['nrm'])
    return veh((loc - half_wh) @ T.T + J)
def unplate(s):                                # scanner mm -> plate frame
    loc = (np.asarray(s, float) - J) @ T + half_wh - F['org']
    return np.c_[loc @ F['e1'] - F['circle'][0], loc @ F['e2'] - F['circle'][1], loc @ F['nrm']]
R = float(F['circle'][2]); c3 = plate([0, 0, 0])[0]; n3 = plate([0, 0, 1])[0] - c3
V = lambda p: cq.Vector(*map(float, p))
circ = lambda a, b, r, h=0: cq.Wire.makeCircle(r, V(plate([a, b, h])[0]), V(n3))
ring = lambda a, b, r, h=0, a0=0, a1=360: plate([[a + r * np.cos(t), b + r * np.sin(t), h] for t in np.radians(np.arange(a0, a1 + .01, 2))])
holes = rep['holes']; bc = rep['bolt_circle']; h4 = bc['predicted_fourth']
r4 = float(np.mean([h['radius'] for h in holes])); d4 = float(np.mean([h['wall_depth'] for h in holes]))
disc = cq.Face.makeFromWires(circ(0, 0, R), [circ(h['a'], h['b'], h['radius']) for h in holes])
full = cq.Face.makeFromWires(circ(0, 0, R), [])
# occluded top-face patches from the archived inferred mesh
im = tm.load(H / 'inferred.ply', process=False); pv = unplate(im.vertices)
top = im.faces[(np.abs(pv[im.faces, 2]) < .05).all(1)]
key, inv = np.unique(np.round(pv[:, :2], 3), axis=0, return_inverse=True); tf = inv.ravel()[top]
ncomp, lab = connected_components(coo_matrix((np.ones(len(tf) * 3), (tf.ravel(), np.roll(tf, 1, 1).ravel())), shape=(len(key),) * 2), directed=False)
patches = []
for l in np.unique(lab[tf[:, 0]]):
    f = tf[lab[tf[:, 0]] == l]; a2 = key[f]; e1_, e2_ = a2[:, 1] - a2[:, 0], a2[:, 2] - a2[:, 0]; ar = .5 * np.abs(e1_[:, 0] * e2_[:, 1] - e1_[:, 1] * e2_[:, 0]).sum()
    if ar < 50: continue
    e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); ue, cnt = np.unique(e, axis=0, return_counts=True); be = ue[cnt == 1]
    nb_ = {}
    for a, b in be: nb_.setdefault(a, []).append(b); nb_.setdefault(b, []).append(a)
    best = None; seen = set()
    for s in nb_:
        if s in seen: continue
        loop = [s]; prev, cur = s, nb_[s][0]; seen.add(s)
        while cur != s and cur not in seen:
            loop.append(cur); seen.add(cur); nxt = [v for v in nb_[cur] if v != prev]; prev, cur = cur, (nxt[0] if nxt else s)
        p = key[loop]
        if best is None or abs(area2(p)) > abs(area2(best)): best = p
    best = rdp(np.vstack([best, best[:1]]), .15)[:-1]; rr = np.hypot(*best.T)
    tool = best * np.where(rr > R - .6, (R + 6) / rr, 1)[:, None]         # push rim vertices outside so the cut leaves no sliver
    patches.append(dict(area_mesh=float(ar), tool=cq.Face.makeFromWires(cq.Wire.makePolygon([V(v) for v in plate(np.c_[tool, tool[:, 0] * 0])], close=True), []),
                        az=float(np.degrees(np.arctan2(*key[f].reshape(-1, 2).mean(0)[::-1])) % 360)))
def planar_faces(s): return [f for f in s.Faces() if f.Area() > 1e-6]
sup_disc = disc; inf_faces = []
for pch in patches:
    sup_disc = sup_disc.cut(pch['tool']); piece = full.intersect(pch['tool'])
    if abs(pch['az'] - 345) < 15: piece = piece.cut(cq.Face.makeFromWires(circ(h4[0], h4[1], r4), []))
    pch['faces'] = planar_faces(piece); pch['area_step'] = sum(f.Area() for f in pch['faces']); inf_faces += pch['faces']
    for k_, f in enumerate(pch['faces']):
        ow = f.outerWire(); pts = np.array([v.toTuple() for e in ow.Edges() for v in [e.positionAt(t) for t in np.linspace(0, 1, 6)[:-1]]])
        add_line('Heel occluded top patch az%03d outline' % round(pch['az']), np.vstack([pts, pts[:1]]), 'inferred')
def bore(a, b, r, depth):
    s = cq.Solid.makeCylinder(r, abs(depth), V(plate([a, b, -abs(depth)])[0]), V(n3))
    return [f for f in s.Faces() if f.geomType() == 'CYLINDER']
sup_faces = planar_faces(sup_disc); bores = sum([bore(h['a'], h['b'], h['radius'], h['wall_depth']) for h in holes], [])
parts['fit'].append(('Heel_plate_top_supported_fit', sup_faces)); parts['fit'].append(('Heel_bores_measured_walls', bores))
parts['inferred'].append(('Heel_plate_top_occluded_inferred', inf_faces)); parts['inferred'].append(('Heel_fourth_bore_inferred', bore(h4[0], h4[1], r4, d4)))
occl = [(238, 246), (334, 355)]; prev = occl[-1][1] - 360
for a0, a1 in occl:
    add_line('Heel plate rim R%.2f az%03d-%03d' % (R, prev % 360, a0), ring(0, 0, R, 0, prev, a0), 'fit')
    add_line('Heel plate rim R%.2f az%03d-%03d occluded' % (R, a0, a1), ring(0, 0, R, 0, a0, a1), 'inferred'); prev = a1
add_line('Heel plate normal at centre (+Z, 50 mm)', plate([[0, 0, 0], [0, 0, 50]]), 'fit')
add_line('Heel plate azimuth zero reference (centre to rim)', plate([[0, 0, 0], [R, 0, 0]]), 'fit')
add_line('Heel bolt circle D%.2f' % (2 * bc['radius']), ring(bc['centre'][0], bc['centre'][1], bc['radius']), 'fit')
for n_, h in enumerate(holes, 1):
    add_line('Heel bore %d axis D%.2f (top to deepest observed wall)' % (n_, 2 * h['radius']), plate([[h['a'], h['b'], 0], [h['a'], h['b'], h['wall_depth']]]), 'measured')
    add_line('Heel bore %d rim' % n_, ring(h['a'], h['b'], h['radius']), 'measured')
add_line('Heel bore 4 axis (predicted from bolt pattern)', plate([[h4[0], h4[1], 0], [h4[0], h4[1], d4]]), 'inferred')
add_line('Heel bore 4 rim (predicted)', ring(h4[0], h4[1], r4), 'inferred')
hm = tm.load(S11 / 'Heel.ply', process=False); hp = unplate(hm.vertices); rr = np.hypot(hp[:, 0], hp[:, 1]); tp = (np.abs(hp[:, 2]) < .5) & (rr < R - 2)
hc = np.array([[h['a'], h['b']] for h in holes]); hv = plate(np.c_[hc, hc[:, :1] * 0])
report['heel'] = dict(
    centre_vehicle_mm=c3.tolist(), normal_vehicle=n3.tolist(), tilt_from_vehicle_Z_deg=float(np.degrees(np.arccos(n3[2]))),
    centre_scanner_check_vs_readme_mm=float(np.linalg.norm(c3 @ G.T + O - [39.09, -284.47, 1656.93])),
    normal_scanner_check_vs_readme=float(np.linalg.norm(n3 @ G.T - [-.9683, -.0890, -.2336])),
    rim_radius_mm=R, archived_top_plane_rms_mm=.109, archived_rim_edge_rms_mm=.21,
    heel_ply_top_vertices_n=int(tp.sum()), heel_ply_top_vertices_abs_h_max_mm=float(np.abs(hp[tp, 2]).max()), heel_ply_max_radius_at_top_mm=float(rr[np.abs(hp[:, 2]) < .05].max()),
    bores=[dict(centre_vehicle_mm=v.tolist(), diameter_mm=2 * h['radius'], circle_fit_rms_mm=h['rms'], wall_points=h['n'], wall_seen_to_mm=-h['wall_depth'],
                radius_from_centre_mm=float(np.hypot(h['a'], h['b'])), azimuth_deg=float(np.degrees(np.arctan2(h['b'], h['a'])) % 360)) for v, h in zip(hv, holes)],
    bore_spacing_mm=[float(np.linalg.norm(hv[0] - hv[1])), float(np.linalg.norm(hv[1] - hv[2]))], bolt_circle_diameter_mm=2 * bc['radius'],
    fourth_bore_predicted_vehicle_mm=plate([h4[0], h4[1], 0])[0].tolist(),
    supported_top_area_mm2=sum(f.Area() for f in sup_faces), archived_observed_flat_area_mm2=rep['top']['observed_flat_area'],
    occluded_patches=[dict(az=p_['az'], area_step_mm2=p_['area_step'], area_archived_mesh_mm2=p_['area_mesh']) for p_ in patches],
    archived_occluded_areas_mm2=[o['area'] for o in rep['top']['occluded_patches']])

# ---------------------------------------------------------------- Study 11 pedal pads: least-squares datum planes
pm = tm.load(S11 / 'source/pedal11/pedals.ply', process=False)
key, inv = np.unique(np.round(pm.vertices, 4), axis=0, return_inverse=True); pf = inv.ravel()[pm.faces]
ncomp, lab = connected_components(coo_matrix((np.ones(len(pf) * 3), (pf.ravel(), np.roll(pf, 1, 1).ravel())), shape=(len(key),) * 2), directed=False)
cnt = np.bincount(lab[pf[:, 0]], minlength=ncomp); pads = np.argsort(-cnt)[:3]; kv = veh(key)
import csv
acc = list(csv.DictReader(open(S15 / 'Accelerator.csv'))); av = veh([[float(r['scanner_x_mm']), float(r['scanner_y_mm']), float(r['scanner_z_mm'])] for r in acc])
planes = []
for l in pads:
    f = pf[lab[pf[:, 0]] == l]; tri = kv[f]; ar = .5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1); cen = tri.mean(1)
    c = (cen * ar[:, None]).sum(0) / ar.sum(); cov = ((cen - c) * ar[:, None]).T @ (cen - c) / ar.sum(); ev_, evec = np.linalg.eigh(cov)
    n = evec[:, 0]; n = n if n[0] < 0 else -n                               # face normal toward the driver (rearward)
    e_long = evec[:, 2] if evec[2, 2] > 0 else -evec[:, 2]; e_wide = np.cross(n, e_long)
    v = kv[np.unique(f)] - c; dn = v @ n; lo, wi = v @ e_long, v @ e_wide
    planes.append(dict(c=c, n=n, e_long=e_long, e_wide=e_wide, ext=[lo.min(), lo.max(), wi.min(), wi.max()], rms=float(np.sqrt((ar * ((cen - c) @ n) ** 2).sum() / ar.sum())),
                       dn=np.percentile(dn, [0, 2.5, 50, 97.5, 100]).tolist(), tris=int(len(f)), area=float(ar.sum()), acc_d=float(np.abs((av - c) @ n).max()),
                       acc_in=bool(np.all((np.abs((av - c) @ e_wide) < 60) & ((av - c) @ e_long > lo.min() - 5) & ((av - c) @ e_long < lo.max() + 5)))))
planes.sort(key=lambda p_: -p_['c'][1])                                     # +Y is the driver side: clutch, brake, accelerator
acc_i = int(np.argmin([np.linalg.norm(av.mean(0) - p_['c']) for p_ in planes])); assert acc_i == 2, acc_i
report['pedals'] = {}
for name, p_ in zip(['Clutch', 'Brake', 'Accelerator'], planes):
    a0, a1, b0, b1 = p_['ext']; cor = np.array([p_['c'] + a * p_['e_long'] + b * p_['e_wide'] for a, b in [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]])
    parts['fit'].append((name + '_pad_datum_plane_fit', [cq.Face.makeFromWires(cq.Wire.makePolygon([V(v) for v in cor], close=True), [])]))
    add_line(name + ' pad datum plane outline', np.vstack([cor, cor[:1]]), 'fit')
    add_line(name + ' pad datum normal (centroid, 50 mm toward driver)', [p_['c'], p_['c'] + 50 * p_['n']], 'fit')
    add_line(name + ' pad long axis (centroid, in plane)', [p_['c'] + a0 * p_['e_long'], p_['c'] + a1 * p_['e_long']], 'fit')
    report['pedals'][name] = dict(centroid_vehicle_mm=p_['c'].tolist(), normal_vehicle=p_['n'].tolist(), long_axis_vehicle=p_['e_long'].tolist(),
                                  extent_long_mm=a1 - a0, extent_wide_mm=b1 - b0, pad_triangles=p_['tris'], pad_area_mm2=p_['area'],
                                  plane_rms_area_weighted_mm=p_['rms'], vertex_offset_min_p2_5_p50_p97_5_max_mm=p_['dn'],
                                  face_angle_from_vertical_deg=float(np.degrees(np.arcsin(abs(p_['n'][2])))))
add_line('Accelerator rim centres P01-P11 odd row', av[0::2], 'measured'); add_line('Accelerator rim centres P02-P12 even row', av[1::2], 'measured')
report['pedals']['Accelerator']['rim_centres_max_abs_offset_from_plane_mm'] = planes[2]['acc_d']
report['pedals']['Accelerator']['rim_centres_vehicle_mm'] = {r['id']: np.round(v, 3).tolist() for r, v in zip(acc, av)}

# ---------------------------------------------------------------- export + readback
colors = dict(fit=cq.Color(.1, .55, .55), base=cq.Color(.55, .55, .55), inferred=cq.Color(.95, .55, .1))
files = dict(fit='Footwell measured-fit.step', base='Footwell base patches.step', inferred='Footwell inferred.step')
report['step'] = {}
for tier, items in parts.items():
    assy = cq.Assembly(name='Footwell_' + tier + '_vehicle_mm')
    for name, fs in items: assy.add(cq.Compound.makeCompound(fs), name=name, color=colors[tier])
    assy.save(str(here / files[tier]))
    back = cq.importers.importStep(str(here / files[tier])).val(); bb = back.BoundingBox()
    report['step'][files[tier]] = dict(parts={n: len(f) for n, f in items}, faces_written=sum(len(f) for _, f in items), faces_read_back=len(back.Faces()),
                                       all_faces_valid=bool(all(f.isValid() for f in back.Faces())), area_written_mm2=sum(f.Area() for _, fs in items for f in fs),
                                       area_read_back_mm2=sum(f.Area() for f in back.Faces()), bbox_min=[bb.xmin, bb.ymin, bb.zmin], bbox_max=[bb.xmax, bb.ymax, bb.zmax])
report['lines'] = {t: sum(l['tier'] == t for l in lines) for t in ('fit', 'measured', 'inferred')}
json.dump(lines, open(here / 'lines.json', 'w'))
json.dump(report, open(here / 'validation.json', 'w'), indent=1)
print(json.dumps(report, indent=1))
