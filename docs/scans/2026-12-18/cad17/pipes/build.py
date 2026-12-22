"""Build editable outside surfaces and measurement references in vehicle mm."""
import csv
import json
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.gp import gp_Ax1, gp_Ax2, gp_Pnt, gp_Dir, gp_Circ
from scipy.interpolate import PchipInterpolator, make_smoothing_spline
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
SCAN = HERE.parents[1]
STUDY4 = SCAN / "Scan study 04"
STUDY6 = SCAN / "Engine study 06"
SETTINGS = json.loads((HERE / "parameters.json").read_text())
LINES = []
REFERENCES = []
VALIDATION = {}
STATIONS = []
PARTS = {}
SCANNER_ORIGIN = np.array([-436.47, 77.49, 1476.83])
DRIVER = np.array([0.10626772, -0.99024609, -0.09011024])


def unit(vec):
    return vec / np.linalg.norm(vec)


FORWARD = unit(np.cross(DRIVER, [-0.988, -0.107, -0.114]))
SCANNER_TO_VEHICLE = np.stack([FORWARD, DRIVER, np.cross(FORWARD, DRIVER)], axis=1)


def vector(vec):
    return cq.Vector(*vec)


def line(name, points, tier="fit", edge=None):
    points = np.asarray(points)
    LINES.append(dict(name=name, points=points.round(4).tolist(), tier=tier))
    if edge is not None:
        REFERENCES.append(edge)


def circle(radius, point, tangent, seam):
    ref = unit(seam - np.dot(seam, tangent) * tangent)
    axis = gp_Ax2(gp_Pnt(*point), gp_Dir(*tangent), gp_Dir(*ref))
    edge = cq.Edge(BRepBuilderAPI_MakeEdge(gp_Circ(axis, radius)).Edge())
    return cq.Wire.assembleEdges([edge]), edge


def loft(wires, ruled=False):
    maker = BRepOffsetAPI_ThruSections(False, ruled, 0.00001)
    maker.SetMaxDegree(3)
    maker.CheckCompatibility(False)
    for wire in wires:
        maker.AddWire(wire.wrapped)
    maker.Build()
    if not maker.IsDone():
        raise RuntimeError("Surface loft failed")
    return cq.Shape.cast(maker.Shape())


def circle_points(radius, point, tangent, seam):
    a = unit(seam - np.dot(seam, tangent) * tangent)
    b = np.cross(tangent, a)
    angles = np.linspace(0.0, 2 * np.pi, 49)
    return point + radius * (np.cos(angles[:, None]) * a + np.sin(angles[:, None]) * b)


def register_ring(name, center, normal, radius, seam, tier="fit"):
    line(name, circle_points(radius, center, normal, seam), tier,
         circle(radius, center, normal, seam)[1])


def register_axis(name, start, end, tier="fit"):
    line(name, [start, end], tier, cq.Edge.makeLine(vector(start), vector(end)))


def export(name, shape, mesh=True):
    if not shape.isValid():
        raise RuntimeError(f"Invalid source BRep for {name}")
    step = HERE / f"{name}.step"
    cq.exporters.export(shape, str(step))
    imported = cq.importers.importStep(str(step)).val()
    if not imported.isValid():
        raise RuntimeError(f"Invalid round-trip STEP for {name}")
    counts = lambda part: [len(part.Faces()), len(part.Edges()), len(part.Solids())]
    if counts(imported) != counts(shape):
        raise RuntimeError(f"Changed topology during STEP export for {name}")
    box = imported.BoundingBox()
    VALIDATION[name] = dict(
        valid=True, faces=len(imported.Faces()), edges=len(imported.Edges()),
        solids=len(imported.Solids()), bounds_mm=np.round(
            [[box.xmin, box.ymin, box.zmin], [box.xmax, box.ymax, box.zmax]], 3
        ).tolist(),
    )
    if mesh:
        points, faces = shape.tessellate(0.22, 0.14)
        display = trimesh.Trimesh([p.toTuple() for p in points], faces)
        PARTS[name] = display
    return imported


def elbow():
    fitted = np.load(STUDY6 / "source/intake03/model_fit.npz")
    origin, outward, a, b = (fitted[key] for key in ("P", "N", "A", "B"))
    h, slope_a, slope_b = fitted["plane"]
    outer = float(fitted["outer"])
    tangent_station, clr, roll, bend, bend_outer = np.load(
        STUDY4 / "Working files/inlet04/fit.npy"
    )
    start = origin + h * outward
    plane_normal = unit(outward - slope_a * a - slope_b * b)
    ingress = -outward
    toward_bend = np.cos(roll) * a + np.sin(roll) * b
    bend_axis = np.cross(ingress, toward_bend)
    tangency_1 = origin + tangent_station * outward
    bend_center = tangency_1 + clr * toward_bend

    def bend_point(angle):
        return tangency_1 + clr * (
            np.sin(angle) * ingress + (1 - np.cos(angle)) * toward_bend
        )

    tangency_2 = bend_point(bend)
    exit_axis = np.cos(bend) * ingress + np.sin(bend) * toward_bend
    exit_length = SETTINGS["intake_outer_wall_limit_mm_from_first_tangent"] - clr * bend
    end = tangency_2 + exit_length * exit_axis
    virtual_corner = tangency_1 + clr * np.tan(bend / 2) * ingress
    arc = cq.Edge.makeThreePointArc(
        vector(tangency_1), vector(bend_point(bend / 2)), vector(tangency_2)
    )
    bend_points = np.array([bend_point(angle) for angle in np.linspace(0, bend, 40)])
    register_axis("Intake axis | lip to tangent 1", start, tangency_1)
    line("Intake axis | fitted bend", bend_points, edge=arc)
    register_axis("Intake axis | tangent 2 to visible outer-wall limit", tangency_2, end)
    register_axis("Intake virtual corner | straight axes", start, virtual_corner)
    register_axis("Intake virtual corner | exit axis", virtual_corner, end)
    register_axis("Intake fitted lip-plane normal", start, start + 38 * plane_normal)

    angles = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    harmonics = np.stack([np.ones_like(angles)] + [
        fn(order * angles) for order in range(1, 4) for fn in (np.cos, np.sin)
    ], axis=1)
    inner_edge, outer_edge = (harmonics @ fitted["contours"]).T
    rays = np.cos(angles[:, None]) * a - np.sin(angles[:, None]) * b
    tilt = rays @ (slope_a * a + slope_b * b)
    # Use the same angular orientation as a circle with its normal along ingress.
    inner_edge, outer_edge = [r[np.r_[0, np.arange(len(r) - 1, 0, -1)]]
                              for r in (inner_edge, outer_edge)]

    def lip_edge(radii):
        values = start + radii[:, None] * (rays + tilt[:, None] * outward)
        curve = cq.Edge.makeSpline([vector(p) for p in values], periodic=True)
        return cq.Wire.assembleEdges([curve]), curve, np.vstack((values, values[0]))

    lip_outer, outer_curve, outer_points = lip_edge(outer_edge)
    lip_inner, inner_curve, inner_points = lip_edge(inner_edge)
    line("Intake fitted outer lip contour", outer_points, edge=outer_curve)
    line("Intake fitted opening contour", inner_points, edge=inner_curve)
    marker_length = min(18.0, exit_length)
    register_axis("Intake exit-axis direction", end - marker_length * exit_axis, end)
    register_ring("Intake first tangent section", tangency_1, ingress, bend_outer, toward_bend)
    register_ring("Intake second tangent section", tangency_2, exit_axis, bend_outer, bend_axis)
    register_ring("Intake visible outer-wall limit section", end, exit_axis, bend_outer, bend_axis)

    blend_point = origin + SETTINGS["intake_mouth_profile_blend_start_mm_from_fit_origin"] * outward
    blend_end = tangency_1
    # Complete the small radius transition before the analytic torus, retaining
    # the measured straight OD and the independently fitted bend/exit OD.
    blend_start = blend_end + SETTINGS["intake_bend_profile_blend_length_mm"] * outward
    blend_circle = circle(outer, blend_point, ingress, a)[0]
    straight_end_circle = circle(outer, blend_start, ingress, a)[0]
    bend_start_circle = circle(bend_outer, blend_end, ingress, a)[0]
    taper_lip = loft([lip_outer, blend_circle], ruled=True)
    straight = loft([blend_circle, straight_end_circle], ruled=True)
    taper_bend = loft([straight_end_circle, bend_start_circle], ruled=True)

    bend_profile = circle(bend_outer, tangency_1, ingress, a)[1]
    turn = BRepPrimAPI_MakeRevol(
        bend_profile.wrapped, gp_Ax1(gp_Pnt(*bend_center), gp_Dir(*bend_axis)), bend
    )
    torus = cq.Shape.cast(turn.Shape())
    exit_face = next(face for face in cq.Solid.makeCylinder(
        bend_outer, exit_length, vector(tangency_2), vector(exit_axis)
    ).Faces() if face.geomType() == "CYLINDER")
    lip_face = cq.Face.makeFromWires(lip_outer, [lip_inner])
    shell = cq.Shell.makeShell(taper_lip.Faces() + straight.Faces() + taper_bend.Faces()
                               + torus.Faces() + [exit_face, lip_face])
    export("intake_elbow", shell)
    VALIDATION["intake_geometry"] = dict(
        lip_center_mm=start.tolist(), lip_normal=plane_normal.tolist(),
        outward_axis=outward.tolist(), exit_axis=exit_axis.tolist(),
        first_tangent_mm=tangency_1.tolist(), second_tangent_mm=tangency_2.tolist(),
        virtual_corner_mm=virtual_corner.tolist(), visible_limit_mm=end.tolist(),
        bend_radius_mm=float(clr), bend_angle_deg=float(np.degrees(bend)),
        lip_to_first_tangent_mm=float(np.linalg.norm(start - tangency_1)),
        lip_to_virtual_corner_mm=float(np.linalg.norm(start - virtual_corner)),
        visible_exit_straight_mm=float(exit_length), straight_od_mm=2 * outer,
        bend_od_mm=2 * bend_outer,
    )
    return start, outward, a


def charge(trace):
    rows = np.loadtxt(STUDY4 / f"Measurements/pipe{trace}_stations.csv", skiprows=1, delimiter=",")
    stat, points, radii = rows[:, 0], rows[:, 1:4], rows[:, 7]
    lo, hi = SETTINGS["charge_first_last_station_mm"][trace]
    kept = (stat >= lo) & (stat <= hi)
    selected = stat[kept]
    splines = [make_smoothing_spline(selected, coord, lam=SETTINGS["charge_coordinate_spline_lambda"])
               for coord in points[kept].T]
    radius_profile = PchipInterpolator(selected, radii[kept])

    def coordinates(station):
        return np.stack([s(station) for s in splines], axis=-1)

    def tangent(station):
        return unit(np.array([s.derivative()(station) for s in splines]))

    seam = np.array([0, 1, 0])
    section_stations = selected
    sections = [circle(float(radius_profile(s)), coordinates(s), tangent(s), seam)[0]
                for s in section_stations]
    faces = []
    for i in range(0, len(sections) - 1, 7):
        faces.extend(loft(sections[i:i + 8]).Faces())
    exterior = cq.Shell.makeShell(faces)
    exported = export(f"charge_pipe_{trace}", exterior)
    centerline_points = coordinates(np.linspace(lo, hi, int((hi - lo) / 2) + 1))
    centerline_edge = cq.Edge.makeSpline([vector(p) for p in centerline_points])
    line(f"Charge trace {trace} | exterior loft centerline", centerline_points, edge=centerline_edge)
    register_ring(f"Charge trace {trace} | first retained station {lo}", coordinates(lo),
                  tangent(lo), float(radius_profile(lo)), seam)
    register_ring(f"Charge trace {trace} | last retained station {hi}", coordinates(hi),
                  tangent(hi), float(radius_profile(hi)), seam)
    interval_metrics = []
    directions = []
    for i, (start, end) in enumerate(SETTINGS["charge_straight_fit_station_intervals_mm"][trace]):
        supported = points[(stat >= start) & (stat <= end)]
        origin = supported.mean(axis=0)
        _, _, axes = np.linalg.svd(supported - origin, full_matrices=False)
        axis = axes[0]
        if np.dot(axis, supported[-1] - supported[0]) < 0:
            axis = -axis
        projected = (supported - origin) @ axis
        segment = origin + projected[:, None] * axis
        register_axis(f"Charge trace {trace} | straight {i + 1} stations {start}–{end}",
                      segment[0], segment[-1])
        interval_metrics.append(dict(stations_mm=[start, end],
                                     supported_span_mm=float(np.linalg.norm(supported[-1] - supported[0])),
                                     axis=axis.tolist(), endpoints_mm=[segment[0].tolist(), segment[-1].tolist()],
                                     line_rms_mm=float(np.sqrt(np.mean(np.sum((supported - segment)**2, axis=1))))))
        directions.append(axis)
    for i, (start, end) in enumerate(SETTINGS["charge_straight_fit_station_intervals_mm"][trace][1:]):
        prev_end = SETTINGS["charge_straight_fit_station_intervals_mm"][trace][i][1]
        s = np.linspace(prev_end, start, max(2, int((start - prev_end) / 2) + 1))
        line(f"Charge trace {trace} | bend interval {i + 1}, {prev_end}–{start}", coordinates(s))
    for i, (start, end) in enumerate(SETTINGS["charge_joint_candidate_brackets_mm"][trace]):
        for s in (start, end):
            idx = list(stat).index(s)
            register_ring(f"Charge trace {trace} | joint candidate {i + 1}, bracket {s}",
                          points[idx], tangent(s), radii[idx], seam)
    for row in rows:
        STATIONS.append([trace, *row[:4], row[7], row[8], lo <= row[0] <= hi])
    fit_displacement = np.linalg.norm(coordinates(selected) - points[kept], axis=1)
    radial_error = []
    for s in selected:
        samples = circle_points(float(radius_profile(s)), coordinates(s), tangent(s), seam)[::6]
        radial_error.extend(exported.distance(cq.Vertex.makeVertex(*point)) for point in samples)
    VALIDATION[f"charge_trace_{trace}_geometry"] = dict(
        retained_stations_mm=[lo, hi], straight_fits=interval_metrics,
        direction_change_deg=[float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))
                              for a, b in zip(directions[:-1], directions[1:])],
        fit_center_displacement_p50_p90_max_mm=np.percentile(fit_displacement, [50, 90, 100]).tolist(),
        cad_to_input_loft_section_p50_p90_max_mm=np.percentile(radial_error, [50, 90, 100]).tolist(),
    )


def axial_coordinates(points, origin, axis):
    delta = points - origin
    height = delta @ axis
    return height, np.linalg.norm(delta - height[:, None] * axis, axis=1)


def read_engine_samples():
    path = STUDY6 / "Engine points.ply"
    with path.open("rb") as stream:
        offset = stream.read(600).index(b"end_header\n") + len(b"end_header\n")
    return np.memmap(path, dtype="<f4", mode="r", offset=offset).reshape(-1, 6)


def clearance(origin, axis, seam):
    length = SETTINGS["trial_extension_length_mm"]
    register_axis("Intake trial extension axis | from existing lip", origin,
                  origin + length * axis, "inferred")
    source = trimesh.load(STUDY6 / "source/Charge.ply", process=False)
    source_xyz = (source.vertices - SCANNER_ORIGIN) @ SCANNER_TO_VEHICLE
    source_tree = cKDTree(source_xyz)
    samples_h, samples_r = axial_coordinates(source_xyz, origin, axis)
    lo, hi = SETTINGS["trial_conflict_interval_mm"]
    candidates = np.flatnonzero((samples_h >= lo) & (samples_h < hi))
    idx = candidates[np.argmin(samples_r[candidates])]
    near = source_xyz[idx]
    station = float(samples_h[idx])
    register_axis("Intake trial | radial offset to prior charge mesh", origin + station * axis, near, "inferred")
    current_mesh = np.concatenate([PARTS[f"charge_pipe_{i}"].vertices for i in (0, 1)])
    current_h, current_r = axial_coordinates(current_mesh, origin, axis)
    current_candidates = np.flatnonzero((current_h >= lo) & (current_h < hi))
    current_idx = current_candidates[np.argmin(current_r[current_candidates])]
    analysis = dict(
        interval_mm=[lo, hi], prior_charge_mesh_closest_station_mm=station,
        prior_charge_mesh_closest_radial_mm=float(samples_r[idx]),
        prior_charge_mesh_closest_point_mm=near.tolist(),
        cad_mesh_closest_station_mm=float(current_h[current_idx]),
        cad_mesh_closest_radial_mm=float(current_r[current_idx]),
        cad_mesh_closest_point_mm=current_mesh[current_idx].tolist(),
        trial_conditions=[],
    )
    raw = read_engine_samples()
    local_samples = []
    for start in range(0, len(raw), 400_000):
        points = (raw[start:start + 400_000, :3] - SCANNER_ORIGIN) @ SCANNER_TO_VEHICLE
        points = points[(points[:, 0] > 910) & (points[:, 1] > 190)]
        h, r = axial_coordinates(points, origin, axis)
        keep = (h >= lo) & (h < hi) & (r <= 45)
        local_samples.append(points[keep])
    local = np.vstack(local_samples)
    _, local_r = axial_coordinates(local, origin, axis)
    nearest_prior = source_tree.query(local, workers=-1)[0]
    for size, (id_mm, wall) in zip(("225", "250"), SETTINGS["trial_diameters_and_walls_mm"]):
        radius = id_mm / 2 + wall
        solid = cq.Solid.makeCylinder(radius, length, vector(origin), vector(axis))
        export(f"intake_trial_{size}", solid, mesh=False)
        for station in np.arange(0, length + 0.1, 10):
            register_ring(f"Intake trial {size} | station {station:g}", origin + station * axis,
                          axis, radius, seam, "inferred")
        intersect = local_r < radius
        near_prior = intersect & (nearest_prior < 2.5)
        analysis["trial_conditions"].append(dict(
            assumed_id_mm=id_mm, assumed_wall_mm=wall, outer_radius_mm=radius,
            registered_points_inside=int(intersect.sum()),
            inside_points_within_2_5_mm_of_prior_charge_mesh=int(near_prior.sum()),
            nearest_prior_charge_radial_clearance_mm=float(samples_r[idx] - radius),
            nearest_cad_charge_radial_clearance_mm=float(current_r[current_idx] - radius),
        ))
    VALIDATION["trial_clearance"] = analysis


def main():
    origin, outward, seam = elbow()
    for trace in (0, 1):
        charge(trace)
    clearance(origin, outward, seam)
    export("pipe_references", cq.Compound.makeCompound(REFERENCES), mesh=False)
    (HERE / "lines.json").write_text(json.dumps(LINES, indent=2) + "\n")
    (HERE / "validation.json").write_text(json.dumps(VALIDATION, indent=2) + "\n")
    with (HERE / "charge_stations.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["trace", "approx_station_mm", "forward_mm", "driver_mm", "up_mm",
                         "fit_outer_radius_mm", "median_radial_residual_mm", "retained_in_cad"])
        writer.writerows(STATIONS)
    print(json.dumps({name: details for name, details in VALIDATION.items() if "valid" in details},
                     indent=2))


if __name__ == "__main__":
    main()
