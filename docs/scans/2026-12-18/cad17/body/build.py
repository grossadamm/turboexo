#!/usr/bin/env python3
"""Recover a scan-supported front ring and CAD references in vehicle millimetres."""
from pathlib import Path
import csv
import json
import re
import sys

import cadquery as cq
import ezdxf
import numpy as np
import trimesh
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.Geom import Geom_BSplineSurface
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array1OfInteger, TColStd_Array1OfReal
from OCP.gp import gp_Pnt
from scipy.interpolate import make_interp_spline
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent.parent
MASTER = ROOT / 'Master assembly 15'
MASTER16 = ROOT / 'Master assembly 16'
sys.path.insert(0, str(MASTER / 'Source'))
from base11 import viewer

CENTER = np.array([55., -390.])
COUNT = 360
ANGLES = np.linspace(0, 2 * np.pi, COUNT, endpoint=False)
RATIO = np.r_[np.linspace(0, .2, 13, endpoint=False), np.linspace(.2, .8, 29, endpoint=False), np.linspace(.8, 1, 14)]
PATCHES = [
    ('Driver cheek', -17, 17),
    ('Driver brow transition', 17, 24),
    ('Upper brow dropout continuity', 24, 94),
    ('Upper brow', 94, 168),
    ('Passenger cheek', 168, 198),
    ('Lower lip', 198, 343),
]
SOURCE = ROOT / 'Body scan 01/Body surface mm.ply'


def vehicle(vertices):
    return viewer(vertices)[:, [0, 2, 1]] * [1000., -1000., 1000.]


def front_ring(mesh):
    xyz = vehicle(mesh.vertices)
    eligible = (xyz[:, 0] >= 1220) & (xyz[:, 2] > -610)
    faces = mesh.faces[eligible[mesh.faces].all(axis=1)]
    used, ids = np.unique(faces, return_inverse=True)
    ids = ids.reshape(-1, 3)
    graph = coo_matrix(
        (np.ones(ids.size, dtype=np.uint8), (ids.ravel(), ids[:, [1, 2, 0]].ravel())),
        shape=(len(used), len(used)),
    ).tocsr()
    _, labels = connected_components(graph, directed=False)
    chosen = (labels[ids] == np.bincount(labels).argmax()).all(axis=1)
    return xyz[faces[chosen]]


def slice_segments(triangles, theta):
    """Intersect triangles with a radial half-plane through the opening center."""
    uy, uz = np.cos(theta), np.sin(theta)
    yz = triangles[:, :, 1:] - CENTER
    h = -uz * yz[:, :, 0] + uy * yz[:, :, 1]
    cut = (h.min(axis=1) < 0) & (h.max(axis=1) >= 0)
    xyz, h, yz = triangles[cut], h[cut], yz[cut]
    radial = uy * yz[:, :, 0] + uz * yz[:, :, 1]
    crossing = ((h >= 0) != (np.roll(h, -1, axis=1) >= 0))
    i, j = np.nonzero(crossing)
    k = (j + 1) % 3
    t = h[i, j] / (h[i, j] - h[i, k])
    r = radial[i, j] + t * (radial[i, k] - radial[i, j])
    x = xyz[i, j, 0] + t * (xyz[i, k, 0] - xyz[i, j, 0])
    rx = np.column_stack((r, x)).reshape(-1, 2, 2)
    return rx[(rx[:, :, 0] > 0).all(axis=1)]


def foremost(segments, radial):
    a, b = segments[:, 0], segments[:, 1]
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (radial[None, :] - a[:, :1]) / (b[:, :1] - a[:, :1])
        x = np.where((t >= 0) & (t <= 1), a[:, 1:2] + t * (b[:, 1:2] - a[:, 1:2]), -np.inf)
    return x.max(axis=0)


def xyz_samples(rx, theta):
    return np.c_[rx[:, 1], CENTER + rx[:, :1] * [np.cos(theta), np.sin(theta)]]


def add_line(lines, name, points, tier):
    assert len(points) > 1
    lines.append(dict(name=name, points=np.asarray(points).round(4).tolist(), tier=tier))


def occ_array(kind, values):
    array = kind(1, len(values))
    for i, value in enumerate(values, 1):
        array.SetValue(i, value.item())
    return array


def clamped_periodic(angles, matrix):
    periodic = make_interp_spline(angles, matrix, bc_type='periodic')
    tangents = ([(1, periodic(angles[0], 1))], [(1, periodic(angles[-1], 1))])
    clamped = make_interp_spline(angles, matrix, bc_type=tangents)
    return clamped.t, clamped.c


def build_surface(angles, grid):
    uknots, uc = clamped_periodic(angles, grid)
    radial = make_interp_spline(RATIO, uc, axis=1)
    assert radial.c.shape[:2] == (len(RATIO), len(uc))
    data = radial.c.swapaxes(0, 1)
    poles = TColgp_Array2OfPnt(1, len(data), 1, len(RATIO))
    for i, row in enumerate(data, 1):
        for j, point in enumerate(row, 1):
            poles.SetValue(i, j, gp_Pnt(*point))
    u, um = np.unique(uknots, return_counts=True)
    v, vm = np.unique(radial.t, return_counts=True)
    return Geom_BSplineSurface(
        poles, occ_array(TColStd_Array1OfReal, u), occ_array(TColStd_Array1OfReal, v),
        occ_array(TColStd_Array1OfInteger, um), occ_array(TColStd_Array1OfInteger, vm), 3, 3,
    )


def validate_step(filename, members):
    target = OUT / filename
    merged = cq.Compound.makeCompound(members)
    assert merged.isValid()
    cq.exporters.export(merged, str(target), exportType='STEP')
    imported = cq.importers.importStep(str(target)).val()
    assert imported.isValid()
    assert len(imported.Faces()) == len(merged.Faces())
    assert len(imported.Edges()) == len(merged.Edges())
    return dict(faces=len(imported.Faces()), edges=len(imported.Edges()))


def surface_point(surface, u, v):
    return surface.Value(u, v).Coord()


def nose_reference(lines, triangle):
    center_rel = triangle[:, :, 1:].mean(axis=1) - CENTER
    tri_angle = np.arctan2(center_rel[:, 1], center_rel[:, 0])

    def at(theta):
        near = abs((tri_angle - theta + np.pi) % (2 * np.pi) - np.pi) < .028
        return slice_segments(triangle[near], theta)

    sections = [at(theta) for theta in ANGLES]
    ends = np.array([[s.min(axis=(0, 1))[0], s.max(axis=(0, 1))[0]] for s in sections])
    bounds = gaussian_filter1d(ends, .8, axis=0, mode='wrap')
    lower = np.maximum(bounds[:, 0], ends[:, 0]) + 2.5
    upper = np.minimum(bounds[:, 1], ends[:, 1]) - 2.5
    grids = []
    observed_nodes = []
    inner = []
    outer = []
    for theta, section, start, stop in zip(ANGLES, sections, lower, upper):
        radii = start + RATIO * (stop - start)
        x = foremost(section, radii)
        valid = np.isfinite(x)
        observed_nodes.append(int(valid.sum()))
        if not valid.all():
            x = np.interp(radii, radii[valid], x[valid])
        grids.append(xyz_samples(np.c_[radii, x], theta))
        nodes = section.reshape(-1, 2)
        inner.append(xyz_samples(nodes[[nodes[:, 0].argmin()]], theta)[0])
        outer.append(xyz_samples(nodes[[nodes[:, 0].argmax()]], theta)[0])

    angles = np.deg2rad(np.arange(-17., 344.))
    # Fair the sampling radius and X together so the coordinate grid is smooth at corners.
    grid = gaussian_filter1d(np.asarray(grids), .80, axis=0, mode='wrap')
    grid[:, :, 0] = gaussian_filter1d(grid[:, :, 0], .65, axis=1, mode='nearest')
    grid = grid[np.arange(-17, 344) % COUNT]
    surface = build_surface(angles, grid)
    np.savez(OUT / 'surface nodes.npz', angles_rad=angles, radial_parameter=RATIO, xyz_vehicle_mm=grid)
    preview = trimesh.Scene()
    face_list = []
    profiles = []
    fill_faces = []
    fill_profiles = []
    fit = {}
    for label, begin, end in PATCHES:
        u, v = np.deg2rad([begin, end])
        patch = surface.Copy()
        patch.Segment(u, v, 0., 1.)
        face = cq.Face(BRepBuilderAPI_MakeFace(patch, u, v, 0., 1., 1e-6).Face())
        continuity = 'dropout' in label
        tier = 'inferred' if continuity else 'fit'
        (fill_faces if continuity else face_list).append(face)
        u_samples = np.linspace(u, v, max(12, int((end - begin) * 1.5)))
        v_samples = np.linspace(0, 1, 51)
        points = [surface_point(patch, uu, vv) for uu in u_samples for vv in v_samples]
        ids = np.arange(len(points)).reshape(len(u_samples), len(v_samples))
        starts = ids[:-1, :-1].ravel()
        span = len(v_samples)
        triangles = np.vstack([starts[:, None] + [0, span, 1], starts[:, None] + [span, span + 1, 1]])
        color = [201, 128, 68, 255] if continuity else [86, 155, 210, 255]
        mesh = trimesh.Trimesh(np.asarray(points)[:, [0, 2, 1]] * [.001, .001, -.001],
                               triangles[:, ::-1], face_colors=color, process=False)
        preview.add_geometry(mesh, geom_name=label, node_name=label)
        for vr, title in [(0, 'inner fit boundary'), (1, 'outer fit boundary')]:
            edge_u = np.linspace(u, v, max(15, end - begin + 1))
            line = [surface_point(surface, sample, vr) for sample in edge_u]
            add_line(lines, f'{label} {title}', line, tier)
            if vr == 0:
                candidates = [edge for edge in face.Edges() if
                              (edge.startPoint() - cq.Vector(*line[0])).Length < 1e-4 or
                              (edge.endPoint() - cq.Vector(*line[0])).Length < 1e-4]
                edge = next(edge for edge in candidates if
                            (edge.startPoint() - cq.Vector(*line[-1])).Length < 1e-4 or
                            (edge.endPoint() - cq.Vector(*line[-1])).Length < 1e-4)
                (fill_profiles if continuity else profiles).append(edge)
        for ratio in np.linspace(0, 1, 5)[1:-1]:
            vals = [surface_point(surface, us, ratio) for us in np.linspace(u, v, 50)]
            add_line(lines, f'{label} longitudinal guide {ratio:.2f}', vals, tier)

        errors = []
        offsets = []
        for degree in np.arange(begin + .5, end, 2.):
            theta = np.deg2rad(degree)
            section = at(theta)
            # Test between the angular fit samples. The ray follows the CAD points,
            # whose angular direction can shift slightly due to boundary smoothing.
            for t in np.linspace(.015, .985, 29):
                point = np.array(surface_point(surface, theta, t))
                yz = point[1:] - CENTER
                azimuth = np.arctan2(yz[1], yz[0])
                rr = np.linalg.norm(yz)
                matched = at(azimuth) if abs((azimuth-theta+np.pi)%(2*np.pi)-np.pi) > 1e-4 else section
                xx = foremost(matched, np.array([rr]))[0]
                offsets.append(float(abs(xx - point[0])))
                if np.isfinite(xx):
                    errors.append(abs(xx - point[0]))
        fit[label] = dict(
            observed_fit_nodes=sum(observed_nodes[i % COUNT] for i in range(begin, end)),
            fit_nodes=(end-begin)*len(RATIO),
            candidates=len(offsets), compared=len(errors),
            abs_x_error_mm_p50_p90_p95_max=np.percentile(errors, [50, 90, 95, 100]).round(3).tolist(),
            area_mm2=round(face.Area(), 1),
        )

    preview.export(OUT / 'Nose exterior.glb')
    inner = np.array(inner)
    outer = np.array(outer)
    add_line(lines, 'Observed inner opening silhouette of X ≥ 1220 scan crop', inner[np.r_[np.arange(COUNT), 0]], 'measured')
    add_line(lines, 'Observed outer extent of X ≥ 1220 scan crop', outer[np.r_[np.arange(COUNT), 0]], 'measured')
    with (OUT / 'observed opening.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['angle_deg', 'inner_x_mm', 'inner_y_mm', 'inner_z_mm', 'outer_x_mm', 'outer_y_mm', 'outer_z_mm'])
        for i, (inside, outside) in enumerate(zip(inner, outer)):
            writer.writerow([i, *inside.round(4), *outside.round(4)])
    dxf = ezdxf.new()
    dxf.units = ezdxf.units.MM
    dxf.layers.new('OBSERVED_OPENING_YZ')
    dxf.modelspace().add_lwpolyline(inner[:, 1:].tolist(), close=True, dxfattribs={'layer': 'OBSERVED_OPENING_YZ'})
    dxf.saveas(OUT / 'Observed opening projection.dxf')
    reloaded = ezdxf.readfile(OUT / 'Observed opening projection.dxf')
    polyline, = reloaded.modelspace().query('LWPOLYLINE')
    assert reloaded.units == ezdxf.units.MM and polyline.closed and np.allclose(polyline.get_points('xy'), inner[:, 1:])
    return face_list, profiles, fill_faces, fill_profiles, fit, [inner.min(axis=0).round(3).tolist(), inner.max(axis=0).round(3).tolist()]


def fit_curve(lines, name, points, periodic=False):
    edge = cq.Edge.makeSpline([cq.Vector(*point) for point in points], periodic=periodic)
    add_line(lines, name, [edge.positionAt(t).toTuple() for t in np.linspace(0, 1, 121)], 'fit')
    return edge


def mount_references(lines):
    edges = []
    fits = json.loads((MASTER16 / 'Build/master16/fits.json').read_text())
    circle = np.linspace(0., 2 * np.pi, 72, endpoint=False)
    for key, label in [
        ('Brackets1', 'Driver upright outer aperture'),
        ('Brackets-1', 'Driver upright inner aperture'),
        ('MirrorMount1', 'Passenger upright outer aperture'),
    ]:
        feature = fits[key]
        cx, cz, r = feature['rim_x_z_radius']
        xx, zz = cx + r * np.cos(circle), cz + r * np.sin(circle)
        x, z = (xx - 1110) / 70, (zz + 490) / 160
        basis = np.column_stack([np.ones(len(x)), x, z, x * z, x * x, z * z, z**3, x * x * z, z * z * x])
        yy = basis @ np.array(feature['coefficients'])
        edges.append(fit_curve(lines, label, np.c_[xx, yy, zz], periodic=True))

    fit_log = (MASTER / 'Evidence/Nose/fit.log').read_text()
    planes = re.findall(r'plane \[\s*(.*?)\]', fit_log)
    # Each source plane is expressed using X − 1150 and Z + 650 in vehicle millimetres.
    plane = [np.fromstring(line, sep=' ') for line in planes]
    holes = re.findall(r'diameter, wall samples \[\s*([-\d.]+)\s+([-\d.]+)\]\s+([\d.]+)\s+(\d+)', fit_log)
    hole_info = []
    for hx, hz, diameter, samples in holes:
        center_x, center_z, size, count = float(hx), float(hz), float(diameter), int(samples)
        # Include only the two holes with the strongest source wall support.
        if count < 500:
            continue
        for i, (a, dx, dz) in enumerate(plane, 1):
            xx = center_x + size / 2 * np.cos(circle)
            zz = center_z + size / 2 * np.sin(circle)
            yy = a + dx * (xx - 1150) + dz * (zz + 650)
            name = f'Driver support bore X {hx} face {i}'
            edges.append(fit_curve(lines, name, np.c_[xx, yy, zz], periodic=True))
        hole_info.append(dict(x_mm=center_x, z_mm=center_z, diameter_mm=size, observed_wall_samples=count))
    return edges, hole_info


def main():
    lines = []
    triangle = front_ring(trimesh.load(SOURCE, process=False))
    faces, curves, fill_faces, fill_curves, fit, opening = nose_reference(lines, triangle)
    mount, holes = mount_references(lines)
    names = list(dict.fromkeys(line['name'] for line in lines))
    assert len(names) == len(lines)
    (OUT / 'lines.json').write_text(json.dumps(lines, separators=(',', ':')) + '\n')
    result = dict(
        source=str(SOURCE.relative_to(ROOT)),
        front_crop_triangles=len(triangle),
        scan_crop_opening_xyz_bounds_mm=opening,
        exterior_step=validate_step('Nose exterior.step', faces),
        opening_step=validate_step('Opening profiles.step', curves),
        continuity_profile_step=validate_step('Upper brow continuity profile.step', fill_curves),
        continuity_step=validate_step('Upper brow continuity.step', fill_faces),
        mount_step=validate_step('Mount references.step', mount),
        surfaces=fit,
        driver_support_holes=holes,
    )
    (OUT / 'validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
