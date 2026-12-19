"""Regenerate scan-supported suspension sections and CAD study geometry."""
import importlib.util
import json
from pathlib import Path
import numpy as np
import trimesh as tm
import cadquery as cq
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.Geom import Geom_BSplineSurface, Geom_CylindricalSurface
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array1OfReal, TColStd_Array1OfInteger
from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from scipy.interpolate import make_interp_spline
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from trimesh.intersections import mesh_plane

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MASTER = ROOT / 'Master assembly 15'
spec = importlib.util.spec_from_file_location('base', MASTER / 'Source/base11.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
O, G = base.O, base.G

def load_crop():
    source = ROOT / 'Aligned points.ply'
    with source.open('rb') as stream:
        offset = stream.read(300).index(b'end_header\n') + 11
    raw = np.memmap(source, '<f4', mode='r', offset=offset).reshape(-1, 6)
    chunks = []
    for chunk in np.array_split(raw, 90):
        xyz = (chunk[:, :3] - O) @ G
        keep = ((xyz > [440, 360, -529]) & (xyz < [910, 730, -115])).all(axis=1)
        chunks.append(np.c_[xyz[keep], chunk[keep, 3:] @ G])
    return np.concatenate(chunks)

def mesh(name):
    result = tm.load(MASTER / 'Source/parts' / f'{name}.ply', process=False)
    result.vertices = (result.vertices - O) @ G
    return result

def chains(segments):
    if not len(segments):
        return []
    path = tm.load_path(segments)
    result = [path.vertices[entity.points] for entity in path.entities if len(entity.points) > 1]
    return sorted(result, key=lambda h: arc(h)[-1], reverse=True)

def arc(points):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]

def resample(points, stations):
    distance = arc(points)
    return np.column_stack([np.interp(stations, distance, v) for v in points.T])

def percent(a):
    return np.percentile(np.abs(a), [50, 90, 95, 99]).round(3).tolist()

def unit(d):
    return d / np.linalg.norm(d)

def vectors(points):
    return [cq.Vector(*p) for p in points]

def helix_basis(q):
    center = np.array([q[0], q[1], -260.])
    axis = unit(np.r_[q[2:4], -1.])
    u = unit(np.cross(axis, [0, 1, 0]))
    return center, axis, u, np.cross(u, axis)

def helix(q, t):
    center, axis, u, w = helix_basis(q)
    angle = -2 * np.pi * t / q[5] + q[6]
    return center + t[:, None] * axis + q[4] * (np.cos(angle)[:, None] * u + np.sin(angle)[:, None] * w)

def wire_dist(q, points):
    center, axis, u, w = helix_basis(q)
    k, radius = -2 * np.pi / q[5], q[4]
    delta = points - center
    axial, x, y = delta @ axis, delta @ u, delta @ w
    phase = np.arctan2(y, x)
    t = (phase - q[6] + 2 * np.pi * np.round((axial * k + q[6] - phase) / (2 * np.pi))) / k
    for _ in range(4):
        angle = k * t + q[6]
        c, s = np.cos(angle), np.sin(angle)
        t -= (t - axial + radius * k * (x * s - y * c)) / (1 + radius * k * k * (x * c + y * s))
    delta = points - helix(q, t)
    return np.linalg.norm(delta, axis=1) - q[7], t, delta

def spring(points):
    prior = np.array([627.716, 549.874, -.05292, .161175, 36.27, 26.3, 1.69, 5.9])
    ranges = np.array([6, 6, .06, .06, 5, 3, 1.5, 3])
    keep = ((points[:, :3] > [560, 480, -347]) & (points[:, :3] < [685, 650, -180])).all(axis=1)
    local = points[keep]
    residual, t, delta = wire_dist(prior, local[:, :3])
    normals = np.abs(np.sum(delta * local[:, 3:], axis=1)) / np.linalg.norm(delta, axis=1)
    local = local[(abs(residual) < 2.8) & (abs(t) < 62) & (normals > .82), :3]
    train = np.floor(local[:, 2] / 2).astype(int) % 4 != 0
    fit = least_squares(lambda a:wire_dist(a, local[train])[0], prior, loss='soft_l1', f_scale=.4,
                        bounds=(prior - ranges, prior + ranges)).x
    residual, t, _ = wire_dist(fit, local)
    span = [-58., 61.]
    center, axis, _, _ = helix_basis(fit)
    add_line('Driver spring fitted axis', center + np.array(span)[:, None] * axis, 'fit')
    path = helix(fit, np.linspace(*span, 400))
    spring_curve = add_line('Driver spring fitted wire centerline', path, 'fit')
    tangent = unit(helix(fit, np.array([span[0] + .001]))[0] - path[0])
    profile = cq.Wire.makeCircle(fit[7], cq.Vector(*path[0]), cq.Vector(*tangent))
    coil = cq.Solid.sweep(profile, [], spring_curve, makeSolid=True, isFrenet=True)
    assert coil.isValid()
    stats = dict(center_at_z_minus_260=center.tolist(), axis=axis.tolist(),
                 mean_diameter_mm=2*fit[4], wire_diameter_mm=2*fit[7], pitch_mm=fit[5], phase_rad=fit[6],
                 fitted_axial_extent_mm=span, samples=len(local), held_out_samples=int(sum(~train)),
                 train_residual_mm=percent(residual[train]), held_out_residual_mm=percent(residual[~train]))
    return coil, stats

def sleeve(name, points, span, initial, angular):
    xx, yy, zz = points[:, :3].T
    keep = (xx > span[0]) & (xx < span[1]) & (yy > 401) & (yy < 455) & (zz > -480) & (zz < -403)
    local = points[keep]
    delta = local[:, 1:3] - initial[:2]
    seed_angle = np.arctan2(delta[:, 1], delta[:, 0])
    keep = (abs(np.linalg.norm(delta, axis=1) - initial[2]) < 2.1)
    keep &= (seed_angle > np.deg2rad(angular[0] - 5)) & (seed_angle < np.deg2rad(angular[1] + 5))
    local = local[keep]
    train = np.floor(local[:, 0] * 4).astype(int) % 4 != 0
    def residual(q, samples):
        return np.linalg.norm(samples[:, 1:3] - q[:2], axis=1) - q[2]
    fit = least_squares(lambda q:residual(q, local[train]), initial, loss='soft_l1', f_scale=.25).x
    y, z, radius = fit
    add_line(f'Driver upper arm {name} sleeve local axis', [[span[0],y,z],[span[1],y,z]], 'inferred')
    surface = Geom_CylindricalSurface(gp_Ax3(gp_Pnt(span[0], y, z), gp_Dir(1,0,0), gp_Dir(0,1,0)), radius)
    a, b = np.deg2rad(angular)
    face = cq.Face(BRepBuilderAPI_MakeFace(surface, a, b, 0., span[1] - span[0], 1e-6).Face())
    mid = np.linspace(a,b,50)
    add_line(f'Driver upper arm {name} sleeve arc', np.c_[np.repeat(np.mean(span), len(mid)), y + radius*np.cos(mid), z + radius*np.sin(mid)], 'fit')
    r = residual(fit, local)
    stats = dict(center_yz_mm=[y,z], outer_diameter_mm=2*radius, x_extent_mm=span,
                 angular_extent_deg=angular, samples=len(local), held_out_samples=int(sum(~train)),
                 train_residual_mm=percent(r[train]), held_out_residual_mm=percent(r[~train]))
    return face, stats

def add_line(name, points, tier):
    points = np.asarray(points)
    lines.append(dict(name=name, points=points.round(5).tolist(), tier=tier))
    edge = (cq.Edge.makeLine(*vectors(points)) if len(points) == 2
            else cq.Edge.makeSplineApprox(vectors(points), tol=.09, minDeg=3, maxDeg=6))
    edges.append(edge)
    return edge

def branch_profile(arm, y, front):
    segments = mesh_plane(arm, [0,1,0], [0,y,0])
    split = np.interp(y, [445,600,643], [600,610,623])
    segments = segments[(segments.mean(axis=1)[:,0] > split) == front]
    pieces = [h if (h[0,0] > h[-1,0]) == front else h[::-1] for h in chains(segments)]
    while len(pieces) > 1:
        separation = np.linalg.norm(np.array([h[-1] for h in pieces])[:,None] - np.array([h[0] for h in pieces]), axis=2)
        np.fill_diagonal(separation, np.inf)
        i,j = np.unravel_index(separation.argmin(), separation.shape)
        if separation[i,j] > 1.4:
            break
        pieces[i] = np.r_[pieces[i], pieces[j]]
        del pieces[j]
    return max(pieces, key=lambda h:arc(h)[-1])

def section_surface(profiles):
    xyz = np.asarray(profiles)
    span = make_interp_spline(xyz[:,0,1], xyz, k=1, axis=0)
    cross = make_interp_spline(np.linspace(0.,1.,xyz.shape[1]), span.c, k=3, axis=1)
    poles = TColgp_Array2OfPnt(1, cross.c.shape[1], 1, cross.c.shape[0])
    for (j,i), p in np.ndenumerate(cross.c[:,:,0]):
        poles.SetValue(i+1,j+1,gp_Pnt(*cross.c[j,i]))
    def knots(k):
        values, counts = np.unique(k,return_counts=True)
        positions = TColStd_Array1OfReal(1,len(values))
        repeats = TColStd_Array1OfInteger(1,len(values))
        for i, (value,count) in enumerate(zip(values,counts),1):
            positions.SetValue(i,float(value))
            repeats.SetValue(i,int(count))
        return positions,repeats
    u, um = knots(span.t)
    v, vm = knots(cross.t)
    surface = Geom_BSplineSurface(poles,u,v,um,vm,span.k,cross.k)
    return cq.Face(BRepBuilderAPI_MakeFace(surface,1e-6).Face())

def branch_faces(arm, scan):
    # Distance along the scanned outer-to-inner fold, omitting interrupted inner lips.
    bands = [('Rear first inboard',False,452,486,3,28), ('Rear second inboard',False,486,520,3,28), ('Rear outboard',False,550,574,3,30),
             ('Forward inboard',True,456,520,4,22), ('Forward middle',True,550,596,4,24),
             ('Forward outboard',True,600,640,4,27)]
    faces, stats = [], {}
    for name,front,lo,hi,a,b in bands:
        profiles = []
        for y in range(lo,hi+1,2):
            profile = branch_profile(arm,y,front)
            if arc(profile)[-1] < b:
                # Narrow band locally where a small edge dropout truncates the profile.
                profile = branch_profile(arm,y+.15,front)
            if arc(profile)[-1] < b:
                continue
            profiles.append(resample(profile,np.linspace(a,b,32)))
        face = section_surface(profiles)
        uv = face._uvBounds()
        sampled = np.array([face.positionAt(u,v).toTuple() for u in np.linspace(*uv[:2],72)
                            for v in np.linspace(*uv[2:],24)])
        d = scan.query(sampled, workers=4)[0]
        stats[name] = dict(y_extent_mm=[float(profiles[0][0,1]),float(profiles[-1][0,1])],
                           profile_strip_arc_from_outer_edge_mm=[a,b], input_sections=len(profiles),
                           validation_samples=len(sampled), raw_nearest_mm=percent(d),
                           maximum_raw_nearest_mm=round(float(d.max()),3))
        assert np.percentile(d,95) < 2.0 and d.max() < 6.0, (name, stats[name])
        faces.append(face)
        add_line(f'Driver upper arm {name.lower()} fold trace', np.asarray(profiles)[:,15], 'fit')
    return faces, stats

def verify_export(filename, shapes):
    obj = cq.Compound.makeCompound(shapes)
    assert obj.isValid() and all(shape.isValid() for shape in shapes), (filename, [shape.isValid() for shape in shapes])
    cq.exporters.export(obj, str(HERE / filename))
    reader = STEPControl_Reader()
    assert reader.ReadFile(str(HERE / filename)) == IFSelect_RetDone
    assert reader.TransferRoots() > 0
    reloaded = cq.Shape.cast(reader.OneShape())
    counts = lambda s:[len(s.Solids()), len(s.Faces()), len(s.Edges())]
    assert reloaded.isValid() and counts(obj)==counts(reloaded), (filename, counts(obj),counts(reloaded))
    def bounds(shape):
        box = Bnd_Box()
        BRepBndLib.Add_s(shape.wrapped, box, False)
        return box.Get()
    assert np.allclose(bounds(obj), bounds(reloaded), atol=.03)
    return dict(solids=counts(reloaded)[0], faces=counts(reloaded)[1], edges=counts(reloaded)[2],
                min_max_xyz_mm=np.round(bounds(reloaded),3).tolist())

lines, edges = [], []
if __name__ == '__main__':
    original = load_crop()
    tree = cKDTree(original[:,:3])
    _, indices = np.unique(np.floor(original[:,:3]/.65),axis=0,return_index=True)
    points = original[indices]
    arm = mesh('UpperArm')
    branch, stats = branch_faces(arm,tree)
    for front, sections in [(False,[455,475,495,515,545,555,570,580]),
                            (True,[455,475,495,515,545,555,570,585,600,615,630,645,660])]:
        for y in sections:
            profile = branch_profile(arm,y,front)
            pts = resample(profile,np.linspace(0,arc(profile)[-1],52))
            add_line(f'Driver upper arm {"forward" if front else "rear"} section Y {y}',pts,'measured')
    lower = mesh('LowerMember')
    for x in [695,720,745,770,795,820,845,870]:
        segments = mesh_plane(lower,[1,0,0],[x,0,0])
        for i, curve in enumerate(chains(segments)[:2],1):
            if arc(curve)[-1] >= 6:
                add_line(f'Driver lower unassigned member section X {x} trace {i}',
                         resample(curve,np.linspace(0,arc(curve)[-1],38)), 'measured')
    sleeves = {}
    sleeve_faces = []
    for name,span,initial,angular in [
        ('rear',[483.5,488.], [422,-437,23], [-23,58]),
        ('forward',[739.,745.], [423,-449,25.4], [-70,70])]:
        face, sleeves[name] = sleeve(name,points,span,initial,angular)
        sleeve_faces.append(face)
    coil, spring_fit = spring(points)
    (HERE/'lines.json').write_text(json.dumps(lines,indent=2)+'\n')
    reports = {file:verify_export(file,shapes) for file,shapes in [
        ('Upper arm visible bands.step',branch), ('Driver sleeve patches.step',sleeve_faces),
        ('Driver spring fitted segment.step',[coil]), ('Driver suspension curves.step',edges)]}
    (HERE/'Fit report.json').write_text(json.dumps(dict(residual_percentiles=[50,90,95,99],
        upper_arm_bands=stats,sleeves=sleeves,spring=spring_fit,step_reimport=reports),indent=2)+'\n')
