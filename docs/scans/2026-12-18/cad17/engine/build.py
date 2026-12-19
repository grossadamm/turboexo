#!/usr/bin/env python3
"""Engine and turbo reference features for CAD study 17.

Reads earlier studies (never writes to them), checks them against Aligned points.ply,
and writes lines.json, validation.json and STEP files next to this script.
Vehicle mm: X forward, Y driver side, Z up. Run: ../.venv/bin/python build.py [--cache DIR]
"""
import argparse, csv, json
from pathlib import Path
import numpy as np, trimesh as tm
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

here = Path(__file__).resolve().parent
root = here.parents[1]

# ---- frame: constants copied from Master assembly 15/Source/base11.py and asserted against its text
_src = (root / 'Master assembly 15/Source/base11.py').read_text()
for lit in ('O=np.array([-436.47,77.49,1476.83])', 'Y=np.array([.10626772,-.99024609,-.09011024])',
            "X=np.cross(Y,[-.988,-.107,-.114])", "G=np.stack([X,Y,np.cross(X,Y)],axis=1)"):
    assert lit in _src, lit
O = np.array([-436.47, 77.49, 1476.83])
Yv = np.array([.10626772, -.99024609, -.09011024])
Xv = np.cross(Yv, [-.988, -.107, -.114]); Xv /= np.linalg.norm(Xv)
G = np.stack([Xv, Yv, np.cross(Xv, Yv)], axis=1)


def veh(s):
    return (np.asarray(s, float) - O) @ G


def unit(v):
    v = np.asarray(v, float); return v / np.linalg.norm(v)


def ang(a, b):
    return float(np.degrees(np.arccos(np.clip(abs(unit(a) @ unit(b)), -1, 1))))


def pct(d, q=(50, 90, 95)):
    return [round(float(x), 3) for x in np.percentile(d, q)]


# ---- scan crops ------------------------------------------------------------------------------
BOXES = {'turbo': ([380, 220, -300], [740, 450, -80]), 'head': ([380, -40, -95], [790, 140, -20])}


def crops(cache):
    if cache and all((cache / f'{k}.npy').exists() for k in BOXES):
        return {k: np.load(cache / f'{k}.npy') for k in BOXES}
    p = root / 'Aligned points.ply'
    head = p.open('rb').read(300)
    assert b'property float nz' in head and b'property float x' in head
    q = np.memmap(p, '<f4', mode='r', offset=head.index(b'end_header\n') + 11).reshape(-1, 6)
    reg = json.loads((root / 'Registration.json').read_text())
    edges = np.cumsum([s['points'] for s in reg['sources']])
    assert edges[-1] == len(q), (edges, len(q))
    Gf, Of = G.astype('f4'), O.astype('f4')
    out = {k: [] for k in BOXES}
    step = 2_000_000
    for i in range(0, len(q), step):
        a = np.asarray(q[i:i + step]); v = (a[:, :3] - Of) @ Gf
        for k, (lo, hi) in BOXES.items():
            m = ((v >= lo) & (v <= hi)).all(1)
            if m.any():
                srcid = np.searchsorted(edges, np.nonzero(m)[0] + i, side='right').astype('f4')
                out[k].append(np.column_stack([v[m], a[m, 3:] @ Gf, srcid]))
    out = {k: np.concatenate(v) for k, v in out.items()}
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        for k, v in out.items():
            np.save(cache / f'{k}.npy', v)
    return out


# ---- fits ------------------------------------------------------------------------------------
def frame_of(d):
    d = unit(d); e1 = unit(np.cross([0, 0, 1], d)); return d, e1, np.cross(d, e1)


def axis_from(par, c0, d0, e1, e2):
    return c0 + par[0] * e1 + par[1] * e2, unit(d0 + par[2] * e1 + par[3] * e2)


def radial(pts, c, d):
    w = pts - c; w = w - np.outer(w @ d, d); r = np.linalg.norm(w, axis=1)
    return r, w / r[:, None]


def fit_cyl(windows, c0, d0, r0, free_dir=True):
    """windows: list of (points Nx6) sharing one axis, separate radii. Iteratively trimmed soft-L1."""
    d0, e1, e2 = frame_of(d0)
    c, d, rr = np.array(c0, float), d0, list(r0)
    for it in range(4):
        tol = 5.0 if it == 0 else 1.5
        sel = []
        for w, r in zip(windows, rr):
            rad, rh = radial(w[:, :3], c, d)
            sel.append(w[(abs(rad - r) < tol) & (abs((w[:, 3:6] * rh).sum(1)) > .8)])
        grp = np.concatenate([np.full(len(s), i) for i, s in enumerate(sel)])
        pts = np.concatenate(sel)[:, :3]

        def res(par):
            cc, dd = axis_from(par, c, d, e1, e2) if free_dir else axis_from([par[0], par[1], 0, 0], c, d, e1, e2)
            return radial(pts, cc, dd)[0] - np.asarray(par[4:])[grp]
        sol = least_squares(res, [0, 0, 0, 0, *rr], loss='soft_l1', f_scale=.2)
        par = sol.x if free_dir else [sol.x[0], sol.x[1], 0, 0, *sol.x[4:]]
        c, d = axis_from(par, c, d, e1, e2); rr = list(sol.x[4:])
        d, e1, e2 = frame_of(d)
    r = abs(res([0, 0, 0, 0, *rr]))
    return dict(c=c, d=d, radii=rr, n=[int(len(s)) for s in sel],
                resid=[pct(r[grp == i], (50, 90)) for i in range(len(sel))])


def at_x(c, d, x):
    return c + d * (x - c[0]) / d[0]


def fit_revolution(pn, c0, d0):
    """Axis of a surface of revolution: every surface normal line meets the axis.
    Bounded to 20 mm and about 14 degrees from the starting axis; hitting a bound means unresolved."""
    d0, e1, e2 = frame_of(d0)
    k = np.linalg.norm(np.cross(pn[:, 3:6], d0), axis=1) > .3
    p, n = pn[k, :3], pn[k, 3:6]

    def res(par):
        c, d = axis_from(par, np.asarray(c0, float), d0, e1, e2)
        m = np.cross(n, d)
        return ((p - c) * m).sum(1) / np.linalg.norm(m, axis=1)
    lim = np.array([20, 20, .25, .25])
    sol = least_squares(res, [0, 0, 0, 0], loss='soft_l1', f_scale=.5, bounds=(-lim, lim))
    c, d = axis_from(sol.x, np.asarray(c0, float), d0, e1, e2)
    return c, d, abs(res(sol.x)), bool((abs(sol.x) > .98 * lim).any())


class Surf:
    def __init__(self, mesh, n=None):
        self.m = mesh
        self.s, self.f = tm.sample.sample_surface(mesh, n or int(max(40000, mesh.area * 2)), seed=17)
        self.t = cKDTree(self.s)

    def closest(self, pts, k=6):
        jj = self.f[self.t.query(pts, k=k)[1]]
        q = tm.triangles.closest_point(self.m.triangles[jj.ravel()], np.repeat(pts, k, 0)).reshape(-1, k, 3)
        d = np.linalg.norm(q - pts[:, None], axis=2); i = d.argmin(1); r = np.arange(len(pts))
        return q[r, i], d[r, i], self.m.face_normals[jj[r, i]]


def icp(surf, pn, gate=2.0, iters=25, seed=3):
    """Point-to-plane rigid refinement of scan points onto the model. Reports the residual move only."""
    p0, n0 = pn[:, :3], pn[:, 3:6]
    q, d, nm = surf.closest(p0)
    keep = (d < gate) & (abs((nm * n0).sum(1)) > .7)
    p0 = p0[keep]
    if len(p0) > 60000:
        p0 = p0[np.random.default_rng(seed).choice(len(p0), 60000, replace=False)]
    if len(p0) < 500:
        return dict(n=int(len(p0)), note='too few gated points')
    cen = p0.mean(0); R = np.eye(3); t = np.zeros(3); first = None
    for _ in range(iters):
        p = (p0 - cen) @ R.T + cen + t
        q, d, nm = surf.closest(p)
        ok = d < gate
        r = ((p - q) * nm).sum(1)
        if first is None:
            first = (pct(abs(r[ok]), (50, 90)), float(np.sqrt(np.mean(r[ok] ** 2))))
        w = np.where(abs(r) < .5, 1, .5 / np.maximum(abs(r), 1e-9)) * ok
        J = np.column_stack([np.cross(p - cen, nm), nm])
        A = (J * w[:, None]).T @ J; x = np.linalg.solve(A, -(J * w[:, None]).T @ r)
        wv = x[:3]; a = np.linalg.norm(wv)
        if a > 0:
            k = wv / a; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
            dR = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
        else:
            dR = np.eye(3)
        R = dR @ R; t = dR @ t + x[3:]
        if a < 1e-6 and np.linalg.norm(x[3:]) < 1e-4:
            break
    p = (p0 - cen) @ R.T + cen + t; q, d, nm = surf.closest(p); ok = d < gate; r = ((p - q) * nm).sum(1)
    ev = np.linalg.eigvalsh(A / max(w.sum(), 1))
    # scale rotational rows by an 80 mm lever so the conditioning is in comparable units
    S = np.diag([1 / 80] * 3 + [1] * 3); evs = np.linalg.eigvalsh(S @ A @ S / max(w.sum(), 1))
    return dict(n=int(len(p0)), gate_mm=gate, before_median_p90_mm=first[0], before_rms_mm=round(first[1], 3),
                after_median_p90_mm=pct(abs(r[ok]), (50, 90)), after_rms_mm=round(float(np.sqrt(np.mean(r[ok] ** 2))), 3),
                scan_to_model_shift_mm=[round(float(v), 3) for v in t], shift_norm_mm=round(float(np.linalg.norm(t)), 3),
                rotation_deg=round(float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))), 3),
                weakest_to_strongest_constraint=round(float(evs[0] / evs[-1]), 4), under_constrained=bool(evs[0] / evs[-1] < .01),
                centroid=[round(float(v), 1) for v in cen])


# ---- main ------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', type=Path); ap.add_argument('--no-step', action='store_true')
    args = ap.parse_args()
    V = {'frame': {'orthonormality_error': float(abs(G.T @ G - np.eye(3)).max()), 'source': 'Master assembly 15/Source/base11.py'}}
    F = []  # features

    def add(name, tier, kind, **kw):
        F.append(dict(name=name, tier=tier, kind=kind, **kw))

    pts = crops(args.cache)
    V['scan_crops'] = {k: dict(points=int(len(v)), box_mm=BOXES[k],
                               by_source=[int((v[:, 6] == i).sum()) for i in range(4)]) for k, v in pts.items()}
    T, H = pts['turbo'], pts['head']

    # ===== head / cover (Engine study 06) =====
    fr = {r['quantity']: np.array([float(r['x']), float(r['y']), float(r['z'])])
          for r in csv.DictReader((root / 'Engine study 06/head06/cover_reference_frame_vehicle_mm.csv').open())}
    Co, Cf, Cd, Cu = fr['origin_crown_midpoint_mm'], fr['forward_unit'], fr['driver_side_unit'], fr['up_unit']
    B = np.array([Cf, Cd, Cu])
    V['cover_frame'] = dict(orthonormality_error=float(abs(B @ B.T - np.eye(3)).max()),
                            pitch_down_deg=round(float(np.degrees(np.arcsin(-Cf[2]))), 3),
                            yaw_to_driver_deg=round(float(np.degrees(np.arctan2(Cf[1], Cf[0]))), 3))
    lm = list(csv.DictReader((root / 'Engine study 06/head06/landmarks.csv').open()))
    xyz = lambda r: np.array([float(r['x_vehicle_mm']), float(r['y_vehicle_mm']), float(r['z_vehicle_mm'])])
    cop = [r for r in lm if r['landmark'].startswith('COP')]
    cp = np.array([xyz(r) for r in cop])
    add('Cover long axis', 'fit', 'line', p=[Co + Cf * (400 - 545) / Cf[0], Co + Cf * (690 - 545) / Cf[0]])
    add('Cover lateral axis', 'fit', 'line', p=[fr['negative_y_crown_mm'], fr['positive_y_crown_mm']])
    add('Cover up axis', 'fit', 'line', p=[Co, Co + Cu * 60])
    crown = {}
    for side, key in (('passenger', 'negative_Y'), ('driver', 'positive_Y')):
        c = np.array([xyz(r) for r in lm if key in r['landmark']])
        m = c.mean(0); u, s, vt = np.linalg.svd(c - m); d = vt[0] * np.sign(vt[0][0])
        resid = (c - m) - np.outer((c - m) @ d, d)
        a, b = at_x(m, d, c[:, 0].min()), at_x(m, d, c[:, 0].max())
        add(f'Cover crown {side}', 'fit', 'line', p=[a, b])
        # scan check: crest height of raw points above the fitted line
        off = []
        for x in np.arange(c[:, 0].min(), c[:, 0].max() + 1, 10):
            pl = at_x(m, d, x); k = (abs(H[:, 0] - x) < 1.1) & (abs(H[:, 1] - pl[1]) < 1.5) & (abs(H[:, 2] - pl[2]) < 6)
            if k.sum() >= 15:
                off.append(np.percentile(H[k, 2], 95) - pl[2])
        crown[side] = dict(samples=int(len(c)), x_span_mm=[float(c[:, 0].min()), float(c[:, 0].max())],
                           angle_to_cover_forward_deg=round(ang(d, Cf), 3),
                           line_resid_rms_y_z_mm=[round(float(np.sqrt(np.mean(resid[:, i] ** 2))), 3) for i in (1, 2)],
                           scan_crest_minus_line_mm=dict(stations=len(off), median=round(float(np.median(off)), 3),
                                                         p10_p90=pct(off, (10, 90))))
    V['cover_crowns'] = crown
    # COP tab openings
    m = cp.mean(0); u, s, vt = np.linalg.svd(cp - m); d = vt[0] * np.sign(vt[0][0]); res = (cp - m) - np.outer((cp - m) @ d, d)
    tabs = []
    for r, c in zip(cop, cp):
        rad = float(r['opening_radius_xy_mm']); dxy = np.hypot(H[:, 0] - c[0], H[:, 1] - c[1]); dz = H[:, 2] - c[2]
        ring = (dxy > rad + 1.5) & (dxy < rad + 5) & (abs(dz) < 3); hole = (dxy < rad - 1.5) & (abs(dz) < 2)
        aring = np.pi * ((rad + 5) ** 2 - (rad + 1.5) ** 2); ahole = np.pi * (rad - 1.5) ** 2
        tabs.append(dict(name=r['landmark'], center=[round(float(v), 2) for v in c], radius_mm=rad, documented_fit_rms_mm=float(r['fit_radial_or_z_rms_mm']),
                         ring_points=int(ring.sum()), ring_median_z_minus_documented_mm=round(float(np.median(dz[ring])), 3) if ring.sum() else None,
                         hole_to_ring_density_ratio=round(float((hole.sum() / ahole) / max(ring.sum() / aring, 1e-9)), 3)))
        add(f'COP tab opening {len(tabs)}', 'fit', 'circle', c=c, n=Cu, r=rad)
    add('COP tab row', 'fit', 'line', p=[m + d * ((cp[0] - m) @ d), m + d * ((cp[-1] - m) @ d)])
    loc = (cp - Co) @ B.T
    V['cop_tabs'] = dict(tabs=tabs, spacing_mm=[round(float(v), 2) for v in np.linalg.norm(np.diff(cp, axis=0), axis=1)],
                         row_pitch_down_deg=round(float(np.degrees(np.arcsin(-d[2]))), 3), row_angle_to_cover_forward_deg=round(ang(d, Cf), 3),
                         row_line_resid_max_mm=round(float(np.linalg.norm(res, axis=1).max()), 3),
                         cover_local_xyz_mm=[[round(float(v), 2) for v in r] for r in loc],
                         normal_note='circle normals use the cover up axis; tab plane normals were not published')
    # measured crown profile sections
    prof = {}
    for r in csv.DictReader((root / 'Engine study 06/head06/cover_crown_profiles_vehicle_mm.csv').open()):
        prof.setdefault((r['section_x_target_mm'], r['positive_y_crown']), []).append(
            [float(r['x_vehicle_mm']), float(r['y_vehicle_mm']), float(r['z_vehicle_mm'])])
    for (x, s), p in prof.items():
        p = np.array(p); p = p[np.argsort(p[:, 1])]
        add(f"Crown section X{x} {'driver' if s == '1' else 'passenger'}", 'measured', 'polyline', p=p)

    # ===== BP-4W inferred lower-engine references (Block study 08) =====
    ref = {r['inferred_reference']: (np.array([float(r['local_X']), float(r['local_Y']), float(r['local_Z'])]),
                                     np.array([float(r['vehicle_X']), float(r['vehicle_Y']), float(r['vehicle_Z'])]))
           for r in csv.DictReader((root / 'Block study 08/Reference.csv').open())}
    L2V = lambda l: Co + np.asarray(l, float) @ B
    V['block08'] = dict(reference_csv_reproduced_max_abs_mm=round(float(max(abs(L2V(l) - v).max() for l, v in ref.values())), 3),
                        bore_pitch_assumed_mm=91.0, cop_tab_mean_spacing_mm=round(float(np.linalg.norm(np.diff(cp, axis=0), axis=1).mean()), 2),
                        cop_tab_minus_bore_local_x_mm=[round(float(loc[i, 0] - ref[f'bore {4 - i}'][0][0]), 2) for i in range(4)],
                        note='deck, bores and crank axis are a layout hypothesis; no lower casting surface or crank pulley was scanned')
    add('Crank axis', 'inferred', 'line', p=[ref['rear axis'][1], ref['front axis'][1]])
    for i in range(1, 5):
        l = ref[f'bore {i}'][0]
        add(f'Bore {i} axis', 'inferred', 'line', p=[L2V(l), L2V([l[0], 0, -401.5])])
        add(f'Bore {i} deck circle', 'inferred', 'circle', c=L2V(l), n=Cu, r=41.5)
    dk = ref['deck midpoint'][0]
    add('Deck plane', 'inferred', 'plane', p=[L2V(dk + [sx * 196, sy * 80, 0]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

    # ===== turbo =====
    pose = list(csv.DictReader((root / 'Engine study 06/turbo06/pose.csv').open()))
    P = lambda r: np.array([float(r['x_mm']), float(r['y_mm']), float(r['z_mm'])])
    D06 = np.array([float(pose[0][k]) for k in ('dx', 'dy', 'dz')]); A06, B06 = P(pose[1]), P(pose[4])
    r06 = [float(pose[1]['radius_mm']), float(pose[4]['radius_mm'])]
    C13 = np.array([597.22, 328.63, -228.01]); D13 = unit([.9795, .0149, -.2009])
    assert 'C=np.array([597.22,328.63,-228.01])' in (root / 'WRX hybrid 15/source/spool12/local.py').read_text()
    wins = lambda dx=0: [T[(T[:, 0] > 450 - dx) & (T[:, 0] < 458 + dx)], T[(T[:, 0] > 669 - dx) & (T[:, 0] < 681 + dx)]]
    W = wins()
    common = fit_cyl(W, A06, D06, r06)
    ind = [fit_cyl([W[i]], [A06, B06][i], D06, [r06[i]]) for i in (0, 1)]
    sens = [fit_cyl(wins(dx), A06, D06, r06)['d'] for dx in (-1, 1)]
    a17, b17 = at_x(common['c'], common['d'], 454), at_x(common['c'], common['d'], 675)
    V['turbo_necks'] = dict(
        documented=dict(p454=A06.round(2).tolist(), p675=B06.round(2).tolist(), direction=D06.round(5).tolist(), od_mm=[round(2 * r, 2) for r in r06]),
        refit_common=dict(p454=a17.round(2).tolist(), p675=b17.round(2).tolist(), direction=common['d'].round(5).tolist(),
                          od_mm=[round(2 * r, 2) for r in common['radii']], points=common['n'], abs_radial_median_p90_mm=common['resid'],
                          angle_to_documented_deg=round(ang(common['d'], D06), 3),
                          offset_from_documented_mm=[round(float(np.linalg.norm(a17 - A06)), 3), round(float(np.linalg.norm(b17 - B06)), 3)],
                          direction_change_for_plus_minus_1mm_windows_deg=[round(ang(s, common['d']), 3) for s in sens]),
        refit_independent=[dict(direction=f['d'].round(5).tolist(), od_mm=round(2 * f['radii'][0], 2), points=f['n'][0],
                                abs_radial_median_p90_mm=f['resid'][0], angle_to_common_deg=round(ang(f['d'], common['d']), 2)) for f in ind],
        independent_axes_differ_deg=round(ang(ind[0]['d'], ind[1]['d']), 2))
    add('Turbo neck datum 06', 'fit', 'line', p=[A06, B06])
    add('Turbo neck datum refit 17', 'fit', 'line', p=[a17, b17])
    for nm, x0, x1, r in (('Exhaust neck exterior', 450, 458, common['radii'][0]), ('Intake side exterior', 669, 681, common['radii'][1])):
        add(nm, 'fit', 'cylinder', p=[at_x(common['c'], common['d'], x0), at_x(common['c'], common['d'], x1)], r=r)
    jc, jd = np.array([677.53, 273.37, -174.58]), unit([.16898, -.01710, .98547])
    add('Discharge joint exterior', 'fit', 'cylinder', p=[jc - jd * 11, jc + jd * 6], r=65.36 / 2)
    add('Discharge joint axis', 'fit', 'line', p=[jc - jd * 40, jc + jd * 40])
    rid = np.array([[float(r['x_mm']), float(r['y_mm']), float(r['z_mm'])] for r in csv.DictReader((root / 'Engine study 06/turbo06/ridge.csv').open())])
    add('Turbine ridge', 'measured', 'polyline', p=rid)
    add('Hybrid model axis', 'inferred', 'line', p=[C13 - D13 * 110, C13 + D13 * 110])

    # shoulder: axis of revolution from scan normals
    sh = tm.load(root / 'WRX hybrid 15/source/spool12/Shoulder.ply', process=False)
    if sh.vertices[:, 2].mean() > 400:
        sh.vertices = veh(sh.vertices)
    ss = tm.sample.sample_surface(sh, 30000, seed=5)[0]
    near = T[cKDTree(ss).query(T[:, :3], distance_upper_bound=.6)[0] < .6]
    cs, ds, rs, hit = fit_revolution(near, C13, D13)
    rng = np.random.default_rng(11); boots = []
    for _ in range(12):
        c_, d_, _r, _h = fit_revolution(near[rng.choice(len(near), len(near) // 2, replace=False)], C13, D13)
        boots.append((ang(d_, ds), float(np.linalg.norm((c_ - cs) - ((c_ - cs) @ ds) * ds))))
    s_ = (near[:, :3] - C13) @ D13
    rad, rh = radial(near[:, :3], C13, D13); e1 = frame_of(D13)[1]
    az = np.degrees(np.arctan2(rh @ np.cross(D13, e1), rh @ e1))
    off = float(np.linalg.norm((C13 - cs) - ((C13 - cs) @ ds) * ds))
    resolved = (not hit) and max(b[0] for b in boots) < 1.0
    V['shoulder_axis'] = dict(points=int(len(near)), axial_span_mm=round(float(np.ptp(s_)), 1),
                              azimuth_span_deg=round(float(np.percentile(az, 99) - np.percentile(az, 1)), 1),
                              direction=ds.round(4).tolist(), hit_bound=hit, resolved=resolved,
                              angle_to_hybrid_axis_deg=round(ang(ds, D13), 2), angle_to_neck_datum_deg=round(ang(ds, D06), 2),
                              offset_from_hybrid_axis_at_C_mm=round(off, 2),
                              normal_line_miss_median_p90_mm=pct(rs, (50, 90)),
                              half_sample_spread_max_deg_mm=[round(max(b[0] for b in boots), 2), round(max(b[1] for b in boots), 2)])
    if resolved:
        add('Shoulder revolution axis 17', 'fit', 'line', p=[cs + ds * ((C13 - cs) @ ds - 60), cs + ds * ((C13 - cs) @ ds + 60)])
    w = C13 - A06; perp = w - (w @ unit(D06)) * unit(D06)
    V['axis_candidates'] = dict(hybrid_vs_neck_datum_deg=round(ang(D13, D06), 2), hybrid_origin_off_neck_datum_mm=round(float(np.linalg.norm(perp)), 2),
                                refit_neck_vs_hybrid_deg=round(ang(common['d'], D13), 2),
                                discharge_to_hybrid_axis_deg=round(float(np.degrees(np.arccos(jd @ D13))), 2),
                                discharge_to_neck_datum_deg=round(float(np.degrees(np.arccos(jd @ unit(D06)))), 2))

    # hybrid model against raw aligned points
    sc = tm.load(root / 'WRX hybrid 15/Hybrid.glb', process=False, force='scene'); nodes = {}
    for n in sc.graph.nodes_geometry:
        mat, k = sc.graph[n]; g = sc.geometry[k].copy(); g.apply_transform(mat)
        v = np.column_stack([g.vertices[:, 0], -g.vertices[:, 2], g.vertices[:, 1]]) * 1000
        nodes[n] = tm.Trimesh(v, g.faces, process=False)
    allv = np.concatenate([m.vertices for m in nodes.values()])
    hs = veh(tm.load(root / 'WRX hybrid 15/Hybrid scanner mm.ply', process=False).vertices)
    tree = cKDTree(T[:, :3]); rows = {}
    for n, m in sorted(nodes.items()):
        s = tm.sample.sample_surface(m, 6000, seed=23)[0]; d = tree.query(s)[0]
        rows[n] = dict(area_mm2=round(float(m.area)), model_to_scan_median_p90_mm=pct(d, (50, 90)), pct_within_1mm=round(float(100 * np.mean(d < 1)), 1))
    parts = sorted({n.replace('Constrained', '').replace('Inferred', '') for n in nodes})
    area = lambda lvl: sum(m.area for n, m in nodes.items() if n.endswith(lvl))
    reg = {}
    for part in ['All', 'Compressor', 'Turbine', 'Center']:
        mesh = tm.util.concatenate([m for n, m in nodes.items() if part == 'All' or n.startswith(part)])
        lo, hi = mesh.bounds; k = ((T[:, :3] > lo - 3) & (T[:, :3] < hi + 3)).all(1)
        reg[part] = icp(Surf(mesh), T[k])
    V['hybrid15'] = dict(glb_vs_scanner_ply_bounds_max_diff_mm=round(float(max(abs(allv.min(0) - hs.min(0)).max(), abs(allv.max(0) - hs.max(0)).max())), 3),
                         parts=parts, constrained_area_fraction=round(float(area('Constrained') / (area('Constrained') + area('Inferred'))), 3),
                         model_to_scan=rows, residual_registration=reg,
                         note='the model was built from these same scans; small residual moves show internal consistency, not dimensional accuracy')

    # ===== outputs =====
    dec = lambda t: 1 if t == 'inferred' else 2
    rl = lambda p, t: [[round(float(v), dec(t)) for v in q] for q in np.atleast_2d(p)]

    def circ(c, n, r, k=48):
        n = unit(n); e1 = unit(np.cross(n, [1, 0, 0])); e2 = np.cross(n, e1); a = np.linspace(0, 2 * np.pi, k + 1)
        return np.asarray(c) + r * (np.outer(np.cos(a), e1) + np.outer(np.sin(a), e2))
    lines = []
    for f in F:
        t = f['tier']
        if f['kind'] in ('line', 'polyline'):
            lines.append(dict(name=f['name'], points=rl(f['p'], t), tier=t))
        elif f['kind'] == 'circle':
            lines.append(dict(name=f['name'], points=rl(circ(f['c'], f['n'], f['r']), t), tier=t))
        elif f['kind'] == 'plane':
            lines.append(dict(name=f['name'], points=rl(list(f['p']) + [f['p'][0]], t), tier=t))
        elif f['kind'] == 'cylinder':
            a, b = map(np.asarray, f['p'])
            lines.append(dict(name=f['name'] + ' axis', points=rl([a, b], t), tier=t))
            for lab, c in (('rear', a), ('front', b)) if abs(unit(b - a)[0]) > .5 else (('lower', a), ('upper', b)):
                lines.append(dict(name=f"{f['name']} {lab} ring", points=rl(circ(c, b - a, f['r']), t), tier=t))
    assert len({l['name'] for l in lines}) == len(lines)
    (here / 'lines.json').write_text(json.dumps(lines, separators=(',', ':')))
    V['outputs'] = dict(lines=len(lines), features=len(F), by_tier={t: sum(f['tier'] == t for f in F) for t in ('fit', 'measured', 'inferred')})
    if not args.no_step:
        V['step'] = export_step(F)
    (here / 'validation.json').write_text(json.dumps(V, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o)))
    print(json.dumps(V, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o)))


def export_step(F):
    import cadquery as cq
    vec = lambda p: cq.Vector(*[float(v) for v in p])
    col = {'fit': cq.Color(.2, .75, .55), 'measured': cq.Color(.9, .7, .2), 'inferred': cq.Color(.9, .45, .25)}
    top = cq.Assembly(name='Engine references 17'); subs = {t: cq.Assembly(name=t) for t in col}; worst = 0; n = 0
    for f in F:
        k = f['kind']
        if k == 'line':
            sh = cq.Edge.makeLine(vec(f['p'][0]), vec(f['p'][1]))
        elif k == 'polyline':
            sh = cq.Wire.makePolygon([vec(p) for p in f['p']])
        elif k == 'circle':
            sh = cq.Edge.makeCircle(float(f['r']), vec(f['c']), vec(unit(f['n'])))
        elif k == 'plane':
            sh = cq.Face.makeFromWires(cq.Wire.makePolygon([vec(p) for p in f['p']], close=True))
        elif k == 'cylinder':
            a, b = map(np.asarray, f['p']); h = float(np.linalg.norm(b - a))
            cyl = cq.Solid.makeCylinder(float(f['r']), h, vec(a), vec(unit(b - a)))
            face = [x for x in cyl.Faces() if x.geomType() == 'CYLINDER'][0]
            sh = cq.Compound.makeCompound([face, cq.Edge.makeLine(vec(a), vec(b))])
        d = here / 'step' / f['tier']; d.mkdir(parents=True, exist_ok=True); path = d / (f['name'] + '.step')
        cq.Assembly(sh, name=f['name'], color=col[f['tier']]).save(str(path), exportType='STEP')
        back = cq.importers.importStep(str(path)).val().BoundingBox(); bb = sh.BoundingBox()
        worst = max(worst, *[abs(getattr(back, a) - getattr(bb, a)) for a in ('xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax')])
        subs[f['tier']].add(sh, name=f['name'], color=col[f['tier']]); n += 1
    for t, s in subs.items():
        top.add(s, name=t)
    top.save(str(here / 'step' / 'Engine references.step'), exportType='STEP')
    return dict(files=n, combined='step/Engine references.step', reimport_bbox_max_diff_mm=float(worst))


if __name__ == '__main__':
    main()
