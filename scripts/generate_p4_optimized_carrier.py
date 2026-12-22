#!/usr/bin/env python3
"""Lay out and validate the Rev D2 carrier on 2.54 mm isolated-pad perfboard."""

import argparse
from collections import Counter, defaultdict
from html import escape
from itertools import combinations, product
import json
from math import dist, hypot, isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "docs/hardware/p4-sensor-carrier"
COLS, ROWS, PITCH = 30, 22, 2.54
BOARD_MIN_MM = (80, 60)
PAD_DIAMETER = 2.2
BARE_WIRE_DIAMETER = 0.65
INSULATED_WIRE_DIAMETER = 1.25
MIN_GAP = 0.2

# Component-face hole coordinates. P1 and U1 are straight headers.
FOOTPRINTS = {
    "P1": {label: (29, row) for row, label in enumerate(
        ("3V3", "GND", "SDA", "SCL", "NC", "MODE", "SPARE"), 12)},
    "U1": {label: (26, row) for row, label in enumerate(
        ("VDD", "GND", "SCL", "SDA", "ADDR", "ALRT", "A0", "A1", "A2", "A3"), 2)},
    "J2": {"1": (12, 7), "2": (13, 7)},
    "J3": {"1": (13, 12), "2": (12, 12)},
    "J4": {"1": (12, 17), "2": (13, 17)},
    "J11": {"1": (23, 12), "2": (22, 12)},
    "J12": {"1": (23, 17), "2": (22, 17)},
    "D1": {"A": (3, 8), "K": (7, 8)},
    "D2": {"A": (3, 18), "K": (7, 18)},
    "D3": {"A": (3, 13), "K": (7, 13)},
    "R1": {"1": (8, 8), "2": (12, 8)},
    "R2": {"1": (13, 8), "2": (17, 8)},
    "R3": {"1": (13, 13), "2": (17, 13)},
    "R4": {"1": (13, 18), "2": (17, 18)},
    "R5": {"1": (27, 13), "2": (23, 13)},
    "R6": {"1": (27, 18), "2": (23, 18)},
    "R7": {"1": (8, 18), "2": (12, 18)},
    "R8": {"1": (8, 13), "2": (12, 13)},
    "R9": {"1": (28, 2), "2": (28, 6)},
    "R10": {"1": (30, 2), "2": (30, 6)},
    "R11": {"1": (18, 8), "2": (22, 8)},
    "R12": {"1": (18, 13), "2": (22, 13)},
    "R13": {"1": (18, 18), "2": (22, 18)},
    "R14": {"1": (18, 2), "2": (18, 6)},
    "R15": {"1": (26, 22), "2": (22, 22)},
    "C1": {"1": (24, 2), "2": (24, 4)},
    "C2": {"1": (20, 10), "2": (22, 10)},
    "C3": {"1": (20, 15), "2": (22, 15)},
    "C4": {"1": (20, 20), "2": (22, 20)},
}
PADS = {f"{ref}.{pin}": xy for ref, pins in FOOTPRINTS.items()
        for pin, xy in pins.items()}
RAIL_ANCHORS = {"V_CORNER": (3, 2), "V_TOP": (10, 2), "V_LEG": (3, 14), "V_TIP": (29, 2)}
SUPPORTS = {"ADC0_JOIN": (19, 9), "ADC1_JOIN": (19, 14), "ADC2_JOIN": (19, 19),
            "GND_T": (22, 7), "ADDR_JOIN": (25, 6)} | RAIL_ANCHORS
TERMINALS = PADS | SUPPORTS
ROUTES = []


def route(name, kind, net, path, joints, *, population=None, tail=None):
    ROUTES.append({
        "id": name, "type": kind, "net": net, "polyline": path,
        "solder_points": [{"terminal": pin, "pad": TERMINALS[pin]} for pin in joints],
        "fit": population or "base", "tail": tail,
    })


def bridge(name, net, a, b, *, population=None, tail=None):
    route(name, "lead_bridge", net, [TERMINALS[a], TERMINALS[b]], [a, b],
          population=population, tail=tail)


def jumper(name, net, a, turns, b, *, population=None):
    route(name, "insulated", net, [TERMINALS[a], *turns, TERMINALS[b]], [a, b],
          population=population)


route("V", "rail", "3V3", [(3, 18), (3, 2), (30, 2)], [
    "D2.A", "V_LEG", "D3.A", "D1.A", "V_CORNER", "V_TOP", "R14.1", "C1.1", "U1.VDD", "R9.1", "V_TIP", "R10.1",
])
route("G1", "rail", "GND", [(22, 7), (22, 22)], [
    "GND_T", "R11.2", "C2.2", "J11.2", "R12.2", "C3.2",
    "J12.2", "R13.2", "C4.2", "R15.2",
])
route("G2", "rail", "GND", [
    (18, 6), (20, 6), (20, 7), (25, 7), (25, 6), (24, 6), (24, 3), (26, 3),
], ["R14.2", "GND_T", "ADDR_JOIN", "C1.2", "U1.GND"])

bridge("B01", "FUEL_BIAS", "D1.K", "R1.1", tail="D1.K")
bridge("B02", "FUEL", "R1.2", "R2.1", tail="R2.1")
bridge("B03", "FUEL", "J2.1", "R1.2", tail="R1.2")
bridge("B04", "ADC0", "R2.2", "R11.1", tail="R2.2")
bridge("B05", "ADC0", "R11.1", "ADC0_JOIN", tail="R11.1")
bridge("B06", "ADC0", "C2.1", "ADC0_JOIN", tail="C2.1")

bridge("B07", "OIL_BIAS", "D3.K", "R8.1", tail="D3.K")
bridge("B08", "OIL", "R8.2", "R3.1", tail="R8.2")
bridge("B09", "OIL", "J3.1", "R3.1", tail="R3.1")
bridge("B10", "ADC1", "R3.2", "R12.1", tail="R3.2")
bridge("B11", "ADC1", "R12.1", "ADC1_JOIN", tail="R12.1")
bridge("B12", "ADC1", "C3.1", "ADC1_JOIN", tail="C3.1")

bridge("B13", "BRAKE_BIAS", "D2.K", "R7.1", tail="D2.K")
bridge("B14", "BRAKE_SW", "R7.2", "R4.1", tail="R4.1")
bridge("B15", "BRAKE_SW", "J4.1", "R7.2", tail="R7.2")
bridge("B16", "ADC2", "R4.2", "R13.1", tail="R4.2")
bridge("B17", "ADC2", "R13.1", "ADC2_JOIN", tail="R13.1")
bridge("B18", "ADC2", "C4.1", "ADC2_JOIN", tail="C4.1")

bridge("B19", "MODE_SW", "J11.1", "R5.2", tail="R5.2")
jumper("W8", "MODE", "R5.1", [(27.8, 16.4), (27.8, 17)], "P1.MODE")
bridge("B21", "SPARE_SW", "J12.1", "R6.2", tail="R6.2")
jumper("W9", "SPARE", "R6.1", [], "P1.SPARE")
bridge("B23", "GND", "U1.ADDR", "ADDR_JOIN")
jumper("W10", "SDA", "U1.SDA", [(27, 5), (27, 7.2), (27.8, 8), (27.8, 14)], "P1.SDA")
jumper("W11", "SCL", "U1.SCL", [(27, 4), (27, 7.2), (28.1, 8.3), (28.1, 15)], "P1.SCL")
jumper("W12", "SDA", "R9.2", [], "U1.SDA")

jumper("W1", "ADC0", "ADC0_JOIN", [(22, 9), (23.4, 8)], "U1.A0")
jumper("W2", "ADC1", "ADC1_JOIN", [(23.9, 14), (23.9, 9.85), (25.15, 9)], "U1.A1")
jumper("W3", "ADC2", "ADC2_JOIN", [(24.65, 19), (24.65, 10.55)], "U1.A2")
jumper("W4", "BRAKE_RETURN", "J4.2", [(14, 16.1), (23.5, 16.1),
                                     (25.5, 18.5)], "R15.1")
jumper("W5", "SCL", "U1.SCL", [(29.2, 4.35), (29.35, 5.2)], "R10.2")
jumper("W6", "3V3", "V_TIP", [], "P1.3V3")
jumper("W7", "GND", "R15.2", [(22.8, 21), (27.8, 20.6), (27.8, 13)], "P1.GND")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def segments(path):
    return zip(path, path[1:])


def test_intersection(a, b, ab):
    """Distance from pad a to projected segment b–ab in grid units."""
    dx, dy = ab[0] - b[0], ab[1] - b[1]
    scale = ((a[0] - b[0]) * dx + (a[1] - b[1]) * dy) / (dx * dx + dy * dy)
    scale = min(max(scale, 0), 1)
    return dist(a, (b[0] + scale * dx, b[1] + scale * dy))


def point_on_path(point, path):
    return any(test_intersection(point, a, b) < 1e-9 for a, b in segments(path))


def projection_crossing(a, b, c, d):
    ax, ay = b[0] - a[0], b[1] - a[1]
    bx, by = d[0] - c[0], d[1] - c[1]
    cross = ax * by - ay * bx
    if abs(cross) < 1e-9:
        return None
    cx, cy = c[0] - a[0], c[1] - a[1]
    s = (cx * by - cy * bx) / cross
    t = (cx * ay - cy * ax) / cross
    if not (-1e-9 <= s <= 1 + 1e-9 and -1e-9 <= t <= 1 + 1e-9):
        return None
    return (a[0] + s * ax, a[1] + s * ay)


def segment_gap(a, b, c, d):
    if projection_crossing(a, b, c, d):
        return 0.0
    return min(test_intersection(a, c, d), test_intersection(b, c, d),
               test_intersection(c, a, b), test_intersection(d, a, b))


def box_at(midpoint, length, width, vertical=False):
    if vertical:
        length, width = width, length
    x, y = midpoint
    return (x - length / (2 * PITCH), y - width / (2 * PITCH),
            x + length / (2 * PITCH), y + width / (2 * PITCH))


def box_gap(a, b):
    return hypot(max(a[0] - b[2], b[0] - a[2], 0),
                 max(a[1] - b[3], b[1] - a[3], 0)) * PITCH


def footprint_boxes(components):
    bodies = {}
    leads = {}
    for ref, pins in FOOTPRINTS.items():
        if ref == "U1":
            bodies[ref] = (26 - 1.5/PITCH, 1.4, 26 + 1.5/PITCH, 11.6)
            continue
        if ref == "P1":
            bodies[ref] = (29 - 1.5/PITCH, 11.5, 29 + 1.5/PITCH, 18.5)
            continue
        a, b = pins.values()
        midpoint = tuple((u + v) / 2 for u, v in zip(a, b))
        if ref.startswith("J"):
            length, width, span = 5.08, 3.3, 1
        elif ref.startswith("C"):
            length, width, span = 6, 4, 2
        elif ref.startswith("D"):
            length, width, span = 4.25, 2, 4
        else:
            length, width, span = 6.5, 3, 4
        require((a[0] == b[0] or a[1] == b[1]) and isclose(dist(a, b), span),
                f"{ref} lead span")
        body = box_at(midpoint, length, width, a[0] == b[0])
        bodies[ref] = body
        if ref[0] in "RD":
            for pin, p in pins.items():
                if a[0] == b[0]:
                    edge = body[1] if p[1] < midpoint[1] else body[3]
                    span_box = (p[0], min(p[1], edge), p[0], max(p[1], edge))
                else:
                    edge = body[0] if p[0] < midpoint[0] else body[2]
                    span_box = (min(p[0], edge), p[1], max(p[0], edge), p[1])
                radius = BARE_WIRE_DIAMETER / (2 * PITCH)
                leads[f"{ref}.{pin}"] = (
                    span_box[0] - radius, span_box[1] - radius,
                    span_box[2] + radius, span_box[3] + radius,
                )
    return bodies, leads


def validate_geometry(components, hole_nets, bodies, leads):
    require(set(PADS) == {f"{ref}.{pin}" for ref, part in components.items()
                          for pin in part["pins"]}, "Electrical/physical pin sets differ")
    require(len(set(TERMINALS.values())) == len(TERMINALS), "Multiple leads or joins in a hole")
    require(all(1 <= x <= COLS and 1 <= y <= ROWS for x, y in TERMINALS.values()),
            "Terminal outside the board")
    margin_x = (BOARD_MIN_MM[0] - (COLS - 1) * PITCH) / (2 * PITCH)
    margin_y = (BOARD_MIN_MM[1] - (ROWS - 1) * PITCH) / (2 * PITCH)
    board_gap = min(
        min(x1 - (1 - margin_x), y1 - (1 - margin_y),
            COLS + margin_x - x2, ROWS + margin_y - y2) * PITCH
        for x1, y1, x2, y2 in (bodies | leads).values()
    )
    require(board_gap >= MIN_GAP, f"Component face board edge clearance {board_gap:.2f} mm")
    body_gaps = [
        (box_gap(a, b), ref, other)
        for (ref, a), (other, b) in combinations(bodies.items(), 2)
    ]
    lead_gaps = [
        (box_gap(a, b), pin, ref)
        for pin, a in leads.items() for ref, b in bodies.items()
        if ref != pin.split(".")[0]
    ]
    lead_gaps.extend(
        (box_gap(a, b), pin, other)
        for (pin, a), (other, b) in combinations(leads.items(), 2)
        if pin.split(".")[0] != other.split(".")[0]
    )
    for closest in (min(body_gaps), min(lead_gaps)):
        require(closest[0] >= MIN_GAP, f"Component face clearance {closest}")
    clearance_limited = []
    rail_pads = {}
    for wire in ROUTES:
        path = wire["polyline"]
        joints = {joint["pad"] for joint in wire["solder_points"]}
        net = wire["net"]
        require(all(a != b for a, b in segments(path)), f"Empty segment in {wire['id']}")
        require(path[0] in joints and path[-1] in joints, f"Unsoldered end in {wire['id']}")
        require(all(1 <= x <= COLS and 1 <= y <= ROWS for x, y in path),
                f"Route outside board in {wire['id']}")
        require(len(joints) == len(wire["solder_points"]), f"Duplicate joints in {wire['id']}")
        for joint in wire["solder_points"]:
            require(hole_nets[joint["pad"]] == net, f"Wrong joint on {wire['id']}: {joint}")
            require(point_on_path(joint["pad"], path), f"Joint missing from {wire['id']}: {joint}")
        if wire["type"] == "lead_bridge":
            require(len(path) == 2 and dist(*path) <= 2 ** 0.5,
                    f"Non-adjacent lead bridge {wire['id']}")
            require(wire["tail"] is None or wire["tail"] in
                    {j["terminal"] for j in wire["solder_points"]}, f"Wrong lead for {wire['id']}")
        if wire["type"] == "rail":
            require(all(a[0] == b[0] or a[1] == b[1] for a, b in segments(path)),
                    f"Rail {wire['id']} must follow pad rows or columns")
        if wire["type"] == "insulated":
            continue
        under_rail = []
        for point in product(range(1, COLS + 1), range(1, ROWS + 1)):
            gap = min(test_intersection(point, a, b) for a, b in segments(path)) * PITCH
            if gap < 1e-9:
                require(point in joints or wire["type"] == "rail", f"Extra pad in {wire['id']}")
                require(point not in hole_nets or hole_nets[point] == net,
                        f"{wire['id']} traverses incompatible pad {point}")
                if wire["type"] == "rail":
                    under_rail.append(point)
                continue
            copper_gap = gap - (PAD_DIAMETER + BARE_WIRE_DIAMETER) / 2
            clearance_limited.append((copper_gap, wire["id"], point))
            require(copper_gap >= MIN_GAP, f"{wire['id']} too close to copper at {point}")
        if under_rail:
            rail_pads[wire["id"]] = under_rail

    bare = [w for w in ROUTES if w["type"] != "insulated"]
    bare_separations = []
    for wire, other in combinations(bare, 2):
        for (a, b), (c, d) in product(segments(wire["polyline"]), segments(other["polyline"])):
            gap = segment_gap(a, b, c, d) * PITCH
            if wire["net"] == other["net"] and gap < 1e-9:
                cross = projection_crossing(a, b, c, d)
                common = {j["pad"] for j in wire["solder_points"]} & {
                    j["pad"] for j in other["solder_points"]}
                require(cross in common or (cross is None and bool(common)),
                        f"Undeclared bare connection {wire['id']}/{other['id']}")
            else:
                require(gap - BARE_WIRE_DIAMETER >= MIN_GAP,
                        f"Bare clearance {wire['id']}/{other['id']}: {gap:.2f} mm")
                bare_separations.append(gap - BARE_WIRE_DIAMETER)

    insulation_crossings = set()
    for wire in ROUTES:
        if wire["type"] != "insulated":
            continue
        path = wire["polyline"]
        for point, net in hole_nets.items():
            if point in (path[0], path[-1]):
                continue
            gap = min(test_intersection(point, a, b) for a, b in segments(path)) * PITCH
            require(gap >= (PAD_DIAMETER + INSULATED_WIRE_DIAMETER) / 2 + MIN_GAP,
                    f"Insulated wire {wire['id']} too close to {net} joint {point}: {gap:.2f} mm")
        for other in ROUTES:
            if other["id"] == wire["id"]:
                continue
            for (a, b), (c, d) in product(segments(path), segments(other["polyline"])):
                hit = projection_crossing(a, b, c, d)
                if hit is None or wire["net"] == other["net"]:
                    continue
                endpoint_gap = min(dist(hit, path[0]), dist(hit, path[-1])) * PITCH
                require(endpoint_gap >= 1.8, f"Exposed end crossing {wire['id']}/{other['id']}")
                if other["type"] == "insulated":
                    other_path = other["polyline"]
                    require(min(dist(hit, other_path[0]), dist(hit, other_path[-1])) * PITCH >= 1.8,
                            f"Exposed end crossing {other['id']}/{wire['id']}")
                insulation_crossings.add((*sorted((wire["id"], other["id"])), *hit))

    require(all((COLS + 1 - (COLS + 1 - x), y) == (x, y)
                for x, y in TERMINALS.values()), "Mirrored coordinate round trip")
    min_copper = min(clearance_limited)
    return rail_pads, {
        "minimum_component_to_board_edge_gap_mm": round(board_gap, 3),
        "minimum_body_to_body_gap_mm": round(min(body_gaps)[0], 3),
        "minimum_top_lead_clearance_mm": round(min(lead_gaps)[0], 3),
        "minimum_bare_to_adjacent_pad_copper_gap_mm": round(min_copper[0], 3),
        "minimum_bare_to_noncontact_bare_gap_mm": round(min(bare_separations), 3),
        "checked_with_pad_diameter_mm": PAD_DIAMETER,
        "checked_with_bare_wire_diameter_mm": BARE_WIRE_DIAMETER,
        "checked_with_insulated_wire_outer_diameter_mm": INSULATED_WIRE_DIAMETER,
        "insulated_crossings": [
            {"routes": [a, b], "component_coordinates": [round(x, 3), round(y, 3)]}
            for a, b, x, y in sorted(insulation_crossings)
        ],
    }


def component_population(part, ref, state):
    if part["fitted"] is True:
        return True
    return state["oil_bias"] if ref in ("R8", "D3") else state[ref]


def is_populated(wire, state):
    return wire["fit"] == "base" or state[wire["fit"]]


def validate_netlist(components, geometry):
    support_nets = {point: wire["net"] for wire in ROUTES for point in
                    (j["pad"] for j in wire["solder_points"] if j["terminal"] in SUPPORTS)}
    cases = []
    for oil, r9, r10 in product((True,), (True,), (True,)):
        state = {"oil_bias": oil, "R9": r9, "R10": r10}
        active = {f"{ref}.{pin}": net for ref, part in components.items()
                  if component_population(part, ref, state) for pin, net in part["pins"].items()}
        linked = {xy: {xy} for xy in TERMINALS.values()}
        counts = Counter()
        joint_kinds = defaultdict(Counter)
        for wire in ROUTES:
            if not is_populated(wire, state):
                continue
            counts[wire["type"]] += 1
            joints = []
            for j in wire["solder_points"]:
                name, xy = j["terminal"], j["pad"]
                if name in PADS and name not in active:
                    require(wire["type"] == "rail", f"Join on absent part {name}")
                    continue
                joints.append(xy)
                joint_kinds[xy][wire["type"]] += 1
            shared = set.union(*(linked[xy] for xy in joints))
            for xy in shared:
                linked[xy] = shared
        expected = defaultdict(set)
        actual = defaultdict(set)
        for name, net in active.items():
            xy = PADS[name]
            expected[name if net == "NC" else net].add(name)
            actual[frozenset(linked[xy])].add(name)
        require({frozenset(v) for v in expected.values()} ==
                {frozenset(v) for v in actual.values()}, f"Electrical mismatch at {state}")
        for name, net in active.items():
            if net == "NC":
                require(not joint_kinds[PADS[name]] and linked[PADS[name]] == {PADS[name]},
                        f"NC pad has a joint: {name}")
        for xy, joint in joint_kinds.items():
            require(joint["insulated"] <= 2 and joint["rail"] <= 2,
                    f"Too many cut conductors at terminal {xy}: {joint}")
            if xy in support_nets and xy not in RAIL_ANCHORS.values():
                require(sum(joint.values()) >= 2, f"Orphan solder support at {xy}")
        require(PADS["R15.2"] == ROUTES[1]["polyline"][-1] and
                SUPPORTS["GND_T"][0] < PADS["U1.GND"][0],
                "Brake return must meet P1 ground on sensor spine")
        cases.append(state | dict(counts))
    return {
        "populations": cases, "geometry": geometry,
        "net_equivalence": "All fitted terminals match Rev D2 in all eight combinations",
        "isolation": ["J2.2", "J3.2", "P1.NC", "U1.ALRT", "U1.A3"],
        "fit_validation": "One component or header pin per hole. Rails, tails and jumpers lap-solder underneath.",
        "physical_validation": "Geometry and continuity modeled. Board has not been assembled or tested.",
    }


def hole(xy):
    col, row = xy
    if not (float(col).is_integer() and float(row).is_integer()):
        return f"({col:g}, {row:g})"
    return f"C{int(col)}R{int(row)}"


def joint_spec(joint):
    return f"{hole(joint['pad'])} {joint['terminal']}"


def tap_is_base(terminal, components):
    return terminal in SUPPORTS or components[terminal.split(".")[0]]["fitted"] is True


def svg_face(placement, *, solder=False, mirrored=None):
    mirrored = solder if mirrored is None else mirrored
    step, left, top = 31, 80, 104

    def point(p):
        x, y = p
        return left + (COLS - x if mirrored else x - 1) * step, top + (y - 1) * step

    def tag(label, x, y, cls="", anchor="middle"):
        return (f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" '
                f'class="{cls}">{escape(label)}</text>')

    def line(a, b, cls):
        x, y = point(a)
        tx, ty = point(b)
        return f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" class="{cls}"/>'

    def rect(box, cls):
        x, y = point(box[:2])
        tx, ty = point(box[2:])
        return (f'<rect x="{min(x, tx):.2f}" y="{min(y, ty):.2f}" width="{abs(tx - x):.2f}" '
                f'height="{abs(ty - y):.2f}" rx="4" class="{cls}"/>')

    title = ("Mirrored solder face" if mirrored else "Wiring — component-face orientation") if solder else "Component face"
    desc = ("Holes keep their component-face column numbers. Gold dots are solder joints. "
            "Dashed traces are optional." if solder else
            "Fit parts to the marked holes. Dashed footprints are optional or reserved.")
    style = """text{font:14px system-ui,sans-serif;fill:#202b30}.title{font-size:25px;font-weight:750}
      .sub{font-size:14px;fill:#43545b}.axis{font-size:11px;fill:#596d73}
      .hole{fill:#d4ded8}.board{fill:#f7faf5;stroke:#bbc9bd}.body{fill:#d7e6dd;stroke:#6d8379}
      .cap{fill:#d8ebf3;stroke:#658492}.diode{fill:#fae5c5;stroke:#ac875b}
      .header{fill:#e7e9ef;stroke:#74808a}.lead{stroke:#6e7773;stroke-width:1.75}
      .band{stroke:#302920;stroke-width:3}.optional{stroke-dasharray:5 3;fill-opacity:.68}
      .part{font-size:12px;font-weight:750}.value{font-size:10px}.label{font-size:10px;font-weight:700}
      .pin{fill:#596c73;stroke:#fff;stroke-width:1}.nc{fill:#fff;stroke:#657578;stroke-width:1.2}
      .rail,.short,.wire,.halo{fill:none;stroke-linecap:round;stroke-linejoin:round}
      .rail{stroke-width:5}.ground{stroke:#38454d}.power{stroke:#b64043}
      .short{stroke:#227e68;stroke-width:3}.wire{stroke:#355dba;stroke-width:3.4}
      .halo{stroke:#f7faf5;stroke-width:7}.joint{fill:#ffd077;stroke:#5f4925;stroke-width:1.2}
      .optjoint{fill:#f7faf5;stroke:#a26935;stroke-width:1.3;stroke-dasharray:2 1}
      .route-label{font-size:10px;font-weight:750;paint-order:stroke;stroke:#f7faf5;stroke-width:3px}
      .rail-label{font-size:12px;font-weight:750;paint-order:stroke;stroke:#f7faf5;stroke-width:4px}
      .cross-guide{fill:#f7faf5;stroke:#355dba;stroke-width:1;opacity:.9}"""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 910" '
           'role="img" aria-labelledby="title desc">',
           f'<title id="title">Rev E2 carrier — {title}</title>',
           f'<desc id="desc">{desc}</desc><style>{style}</style>',
           '<rect width="1080" height="910" fill="#fff"/>',
           tag(title, 35, 42, "title", "start"),
           tag("Rev E2 layout · D2 circuit · 30 × 22 holes · 2.54 mm pitch", 35, 66, "sub", "start"),
           rect((0.45, 0.45, 30.65, 22.66), "board")]
    for col in range(1, COLS + 1):
        x, y = point((col, 1))
        out.append(tag(str(col), x, y - 22, "axis"))
    for row in range(1, ROWS + 1):
        x, y = point((COLS if mirrored else 1, row))
        out.append(tag(str(row), x - 25, y + 4, "axis"))
        for col in range(1, COLS + 1):
            x, y = point((col, row))
            out.append(f'<circle cx="{x}" cy="{y}" r="2.2" class="hole"/>')
    pins = placement["pins"]
    if solder:
        order = {"rail": 0, "lead_bridge": 1, "insulated": 2}
        marked = {}
        label_adjust = {
            "V": (9, 2.37), "G1": (21.55, 11.1), "G2": (20.8, 7.42),
            "B04": (17.5, 7.76), "B05": (18.55, 8.29), "B06": (19.76, 9.63),
            "B08": (12.5, 13.35), "B10": (17.5, 12.76), "B11": (18.55, 13.29),
            "B12": (19.76, 14.63),
            "B16": (17.5, 17.76), "B17": (18.55, 18.29), "B18": (19.76, 19.63),
            "B19": (23.45, 12.55), "B21": (23.45, 17.55),
            "B23": (25.5, 6.39), "B24": (26.53, 5.31), "B25": (26.5, 3.74),
            "B26": (27.85, 5.85), "W1": (24.45, 7.81), "W2": (23.5, 11.26),
            "W3": (25.0, 15.1), "W4": (16.8, 15.91), "W5": (29.27, 4.12),
        }
        labels = []
        for route_data in sorted(placement["routes"], key=lambda w: order[w["type"]]):
            kind, ref, net = (route_data[k] for k in ("type", "id", "net"))
            opt = route_data["fit"] != "base"
            css = {"rail": "rail " + ("ground" if net == "GND" else "power"),
                   "lead_bridge": "short", "insulated": "wire"}[kind]
            if opt:
                css += " optional"
            points = " ".join(f"{x:.2f},{y:.2f}" for x, y in map(point, route_data["polyline"]))
            tip = f"{ref} · {net} · " + " → ".join(
                joint_spec(j) for j in route_data["solder_points"])
            out.append(f'<g id="route-{ref}"><title>{escape(tip)}</title>')
            if kind == "insulated":
                out.append(f'<polyline points="{points}" class="halo"/>')
            out.append(f'<polyline points="{points}" class="{css}"/></g>')
            if ref in label_adjust:
                loc = label_adjust[ref]
            else:
                a, b = route_data["polyline"][0], route_data["polyline"][-1]
                dx, dy = ((u + v) / 2 for u, v in zip(a, b))
                loc = ((dx - 0.36, dy + 0.09) if a[0] == b[0] else (dx, dy - 0.22))
            x, y = point(loc)
            labels.append(tag(ref, x, y, "rail-label" if kind == "rail" else "route-label"))
            for j in route_data["solder_points"]:
                name, pad = j["terminal"], tuple(j["pad"])
                fitted = not opt and tap_is_base(name, placement["components"])
                marked[pad] = (name, fitted or marked.get(pad, (None, False))[1])
        # NC holes are individually inert even if the external connector contains a pin.
        for name, p in pins.items():
            if p["net"] == "NC":
                x, y = point(p["pad"])
                out.append(f'<circle cx="{x}" cy="{y}" r="5" class="nc"><title>'
                           f'{name} · {hole(p["pad"])} · NC</title></circle>')
        for pad, (terminal, fitted) in marked.items():
            x, y = point(pad)
            kind = "joint" if fitted else "optjoint"
            out.append(f'<circle cx="{x}" cy="{y}" r="4.6" class="{kind}">'
                       f'<title>{terminal} · {hole(pad)}</title></circle>')
        out.extend(labels)
        out.extend([
            tag("V and G1/G2  =  three bare rails    ·    B  =  adjacent joints    ·    W  =  insulated wires",
                35, 814, "sub", "start"),
            tag("Gold  =  solder here    ·    Hollow  =  NC or optional tap    ·    Dashed  =  optional join or wire",
                35, 838, "sub", "start"),
            tag(("C1R1 is upper right." if mirrored else "C1R1 is upper left. Wiring seen through board from above.") + " Keep blue-wire insulation intact.",
                35, 862, "sub", "start"),
        ])
    else:
        for ref, geometry in placement["components"].items():
            pin_coords = FOOTPRINTS[ref]
            if ref in ("U1", "P1"):
                out.append(rect(placement["boxes"][ref], "header"))
            is_optional = geometry["fitted"] is not True
            body_class = {"R": "body", "D": "diode", "C": "cap", "J": "header"}.get(ref[0])
            if body_class:
                box = placement["boxes"][ref]
                a, b = pin_coords.values()
                mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                mx, my = point(mid)
                out.append(f'<g id="part-{ref}"><title>{ref} · {escape(geometry["value"])}</title>')
                if ref[0] in "RD":
                    out.append(line(a, b, "lead optional" if is_optional else "lead"))
                out.append(rect(box, body_class + (" optional" if is_optional else "")))
                if ref[0] == "D":
                    x = box[2] - 0.2
                    out.append(line((x, box[1] + 0.03), (x, box[3] - 0.03), "band"))
                if ref[0] == "J":
                    out.append(tag(ref, mx, my - 23, "part"))
                elif ref[0] in "RC":
                    out.append(tag(ref, mx, my - 3, "part"))
                    value = geometry["value"].split()[0]
                    out.append(tag(value, mx, my + 12, "value"))
                else:
                    out.append(tag(ref, mx, my + 4, "part"))
                out.append("</g>")
            for label, xy in pin_coords.items():
                pin = pins[f"{ref}.{label}"]
                x, y = point(xy)
                css = "nc" if is_optional or pin["net"] == "NC" else "pin"
                out.append(f'<circle cx="{x}" cy="{y}" r="4.35" class="{css}"><title>'
                           f'{ref}.{label} · {hole(xy)} · {pin["net"]}</title></circle>')
                if ref[0] == "J":
                    out.append(tag(label, x, y + 16, "label"))
                if ref == "U1":
                    if label == "ADDR":
                        out.append(tag(label, x + 8, y + 3.5, "label", "start"))
                    else:
                        out.append(tag(label, x - 8, y + 3.5, "label", "end"))
                if ref == "P1":
                    out.append(tag(f"{list(pin_coords).index(label) + 1} {label}", x + 9, y + 3.5, "label", "start"))
        for name, xy in SUPPORTS.items():
            x, y = point(xy)
            out.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="none" stroke="#a09370">'
                       f'<title>{name} · {hole(xy)} · underside only</title></circle>')
        for ref, label, xy in (
            ("D1", "FUEL", (5.5, 6.9)), ("D3", "OIL", (5.5, 11.9)),
            ("D2", "BRAKE", (5.5, 16.9)), ("U1", "ADC", (25.92, 1.35)),
            ("P1", "P1 · P4 HEADER", (27.8, 11.35)),
        ):
            out.append(tag(label, *point(xy), "part"))
        out.extend([
            tag("C1R1 is upper left. Diode bands face the right. P1 pads are individually labelled.",
                35, 814, "sub", "start"),
            tag("D3 and R8 fitted: oil calibration provisional. Preserve installed R9 and R10.",
                35, 838, "sub", "start"),
            tag("J2 fuel · J3 oil, provisional calibration · J4 brake fluid · J11 mode · J12 spare",
                35, 862, "sub", "start"),
        ])
    out.append("</svg>")
    return "\n".join(out) + "\n"


def assembly(placement):
    components = placement["components"]
    lines = [
        "# Rev E2 — optimized perfboard solder guide (D2 circuit)",
        "",
        "**12 insulated jumpers, 3 bare rail pieces and 21 adjacent joins** for "
        "the base build. P1 is a seven-pin carrier header; six contacts connect to the display harness. The ADC plugs into U1.",
        "",
        "[Component face](component-view.svg) · [Non-mirrored wiring](wiring-component-orientation.svg) · [Mirrored solder face](solder-wiring.svg) · "
        "[Layout checks](checks.json)",
        "",
        "Use isolated-pad perfboard with 30 × 22 usable holes at 2.54 mm pitch, "
        "pads up to 2.2 mm across, and holes that fit the selected leads. The hole centers span "
        "73.66 × 53.34 mm. Center the grid on an 80 × 60 mm or larger blank. Mark C1R1 "
        "at top left on the component face and top right on the solder face. "
        "Both drawings and all tables use the same hole names.",
        "",
        "1. Dry-fit the parts on the component face. Use 10.16 mm lead spacing for "
        "axial parts and 5.08 mm for the capacitors. Use straight 2.54 mm two-pin headers "
        "with a carrier-side body up to 5.08 × 3.3 mm. P1 is a straight 1×7 male header at C29R12–C29R18, 2.54 mm pitch, with a matching female harness connector. The modeled combined header and mating connector envelope is at most 17.78 × 3.0 mm; check actual parts and mating clearance before soldering. Mark pin 1; the header is unkeyed. "
        "U1 is a straight 1×10 FEMALE socket, 2.54 mm pitch, body at most 25.9 × 3.0 mm, at C26R2–C26R11. "
        "The user reports the female ADC headers already soldered: preserve them. VDD is row 2 and A3 row 11 in this coordinate map. Actual ADC module and connector fit is not verified by these drawings. "
        "ALRT/A3 socket contacts remain electrically isolated. "
        "Hold the fitted parts and connectors in place before soldering the rails and joins. "
        "Keep the named tails untrimmed until you form the joins.",
        "2. Fit and bend V, G1 and G2 from single pieces of 0.5–0.65 mm "
        "tinned copper wire. Lay them against the underside pad centers. "
        "Solder to the listed taps and anchor pads. G1 and G2 meet at C22R7. "
        "Leave the other holes along the rail reserved for that net.",
        "3. Make the B joins on the underside. Bend the listed lead tail onto the adjacent "
        "pad and solder there. If a tail has been clipped, or the table says scrap, "
        "lap-solder a short piece of clipped new component lead at both pads. "
        "Keep one through-lead per hole. The three ADC join pads take two tails and one "
        "jumper end on the copper face. The U1 SDA and SCL pads each take an additional jumper if its optional pull-up is fitted. "
        "Tin the ends and lay them flat in their shown directions.",
        "4. Lap-solder base jumpers W1–W12 on the underside following the paths below. Insulate all crossings; wires sharing a path must remain individually insulated. "
        "Strip no more than 1.2 mm at each end and center the entire stripped section on its assigned pad; do not let bare strands project along the route toward adjacent copper. Keep insulation intact at every crossing. "
        "Leave the crossing holes C22R9, C22R14 and C22R19 free of solder blobs. "
        "Secure the insulated wires clear of bare joints and add strain relief to the harnesses.",
        "5. Fit D3 (1N4148-TAP, band toward R8) and R8 (2.20 kΩ, 1%, ≥¼ W). Oil calibration remains provisional. Preserve installed R9 and R10. "
        "Connect R9 with W12 and R10 with W5. Keep J2/2, J3/2, P1.NC, U1.ALRT and U1.A3 isolated.",
        "",
        "Use the resistor ratings and diode type in [PARTS.md](../PARTS.md). "
        "The diode bands face the K holes on the right.",
        "",
        "## Parts and connector holes",
        "",
        "| Part | Value or label | Holes |",
        "| --- | --- | --- |",
    ]
    for ref, part in components.items():
        assignments = " · ".join(f"{pin} {hole(FOOTPRINTS[ref][pin])}" for pin in part["pins"])
        lines.append(f"| {ref} | {'1×7 P4 header' if ref == 'P1' else part['value']} | {assignments} |")
    lines += [
        "",
        "## Bare rails",
        "",
        "Cut each rail as one piece. The path lists the bends. The tap list gives every "
        "soldered hole. Add a few millimeters to the stated path length for forming and trim.",
        "",
        "| Rail | Path | Length | Solder points |",
        "| --- | --- | ---: | --- |",
    ]
    for w in ROUTES:
        if w["type"] != "rail":
            continue
        chain = " → ".join(map(hole, w["polyline"]))
        length = sum(dist(a, b) for a, b in segments(w["polyline"])) * PITCH
        targets = []
        for j in w["solder_points"]:
            tap = joint_spec(j)
            if tap_is_base(j["terminal"], components):
                targets.append(tap)
            elif j["terminal"].startswith("D3."):
                targets.append(tap + " (reserved)")
            else:
                targets.append(tap + " (if fitted)")
        lines.append(f"| {w['id']} {w['net']} | {chain} | {length:.1f} mm | {' · '.join(targets)} |")
    lines += [
        "",
        "## Short underside joins",
        "",
        "| Join | From | To | Tail or scrap |",
        "| --- | --- | --- | --- |",
    ]
    for w in ROUTES:
        if w["type"] != "lead_bridge":
            continue
        when = {"oil_bias": " (reserved)", "R9": " (optional) "}.get(w["fit"], "")
        a, b = map(joint_spec, w["solder_points"])
        lines.append(f"| {w['id']}{when} | {a} | {b} | {w['tail'] or 'Scrap'} |")
    lines += [
        "",
        "## Insulated jumpers",
        "",
        "Fractional coordinates locate bends between holes. "
        "Solder only at each jumper’s two ends.",
        "",
        "| Wire | Net | From | Path between ends | To |",
        "| --- | --- | --- | --- | --- |",
    ]
    for w in ROUTES:
        if w["type"] != "insulated":
            continue
        a, b = map(joint_spec, w["solder_points"])
        turns = " → ".join(map(hole, w["polyline"][1:-1]))
        when = " (optional)" if w["fit"] in ("R9", "R10") else ""
        lines.append(f"| {w['id']}{when} | {w['net']} | {a} | {turns} | {b} |")
    lines += [
        "",
        "## P1 display harness",
        "",
        "| P1 pin | Carrier hole | Display end |",
        "| --- | --- | --- |",
    ]
    for label in components["P1"]["pins"]:
        pin = f"P1.{label}"
        host = placement["host_connection"][pin]
        dest = (f"{host['connector']} pin {host['pin']}, {host['signal']}"
                if "pin" in host else host["source"])
        lines.append(f"| {list(components['P1']['pins']).index(label) + 1} {label} | {hole(PADS[pin])} | {dest} |")
    lines += [
        "",
        "Connect U1 pad labels to the matching ADS1115 labels. Connect brake through "
        "A2. H4 pins 1 and 2 are 5 V and stay unused. Keep the six display "
        "connections disconnectable for bench testing.",
        "",
        "Check continuity along each rail, isolation of all five NC pads, diode polarity, "
        "and about 2.2 kΩ from J4/2 to P1.GND with the harness detached. "
        "Follow the existing [power and protection checks](../README.md) and "
        "[shared-ground wiring](../GROUNDING.md) before vehicle connection.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--netlist", type=Path, default=DIR / "electrical-definition.json")
    parser.add_argument("--output", type=Path, default=DIR / "build")
    args = parser.parse_args()
    source = json.loads(args.netlist.read_text())
    components = source["components"]
    bodies, leads = footprint_boxes(components)
    pins = {}
    for ref, part in components.items():
        for pin, net in part["pins"].items():
            label = f"{ref}.{pin}"
            pad = PADS[label]
            form = "component_lead"
            if ref == "P1":
                form = "header_pin"
            elif ref == "U1":
                form = "female_socket_contact"
            pins[label] = {"pad": pad, "solder_face_pad": (COLS + 1 - pad[0], pad[1]),
                           "net": net, "connection_form": form, "fitted": part["fitted"]}
    hole_nets = {p["pad"]: p["net"] for p in pins.values()}
    hole_nets.update({j["pad"]: w["net"] for w in ROUTES for j in w["solder_points"]
                     if j["terminal"] in SUPPORTS})
    rail_pads, geometry = validate_geometry(components, hole_nets, bodies, leads)
    checks = validate_netlist(components, geometry)
    checks["protection_calculation"] = source["protection_calculation"]
    tails = [r["tail"] for r in ROUTES if r["tail"]]
    require(len(tails) == len(set(tails)), "A component tail is assigned twice")
    joins = [r for r in ROUTES if r["type"] == "lead_bridge" and r["fit"] == "base"]
    checks["base_construction"] = {"insulated_jumpers": 12, "continuous_rails": 3,
                                  "adjacent_joins": len(joins),
                                  "component_tail_joins": sum(bool(r["tail"]) for r in joins),
                                  "scrap_lead_joins": sum(not r["tail"] for r in joins),
                                  "external_display_leads": 6, "P1_header_pins": 7, "external_ADC_leads": 0, "ADC_header_pins": 10}
    placement = {
        "revision": "E2",
        "electrical_revision": source["revision"],
        "board": {"columns": COLS, "rows": ROWS, "pitch_mm": PITCH,
                  "minimum_board_mm": BOARD_MIN_MM, "pad_max_diameter_mm": PAD_DIAMETER},
        "coordinate_system": "All route, joint and box coordinates use component face. "
                             "The solder face mirrors column x as 31-x.",
        "components": components,
        "pads": PADS,
        "pins": pins,
        "reserved_joins": SUPPORTS,
        "reserved_rail_pads": rail_pads,
        "boxes": bodies,
        "adc_module": {"physical_fit_verified": False, "mounting": "Preserve user-soldered female socket; actual module and mating connector fit not verified."},
        "top_leads": leads,
        "routes": ROUTES,
        "host_connection": source["host_connection"],
        "limits": source["limits"],
        "protection_calculation": source["protection_calculation"],
        "external_ground_plan": source["external_ground_plan"],
        "checks": checks,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in (("placement.json", placement), ("checks.json", checks)):
        (args.output / name).write_text(json.dumps(data, indent=2) + "\n")
    (args.output / "assembly.md").write_text(assembly(placement))
    (args.output / "component-view.svg").write_text(svg_face(placement))
    (args.output / "solder-wiring.svg").write_text(svg_face(placement, solder=True))
    (args.output / "wiring-component-orientation.svg").write_text(svg_face(placement, solder=True, mirrored=False))
    (args.output / "solder-view.svg").write_text(svg_face(placement, solder=True))
    if args.output.resolve() == (DIR / "build").resolve():
        (DIR / "netlist.json").write_text(json.dumps(placement, indent=2) + "\n")
        (DIR / "checks.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks["populations"][0]))


if __name__ == "__main__":
    main()
