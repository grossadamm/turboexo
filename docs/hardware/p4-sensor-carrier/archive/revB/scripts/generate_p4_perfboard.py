#!/usr/bin/env python3
"""Lay out and verify the Rev B perfboard from its electrical netlist."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from math import dist, hypot
import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CARRIER = ROOT / "docs/hardware/p4-sensor-carrier"
OUT = CARRIER / "build"
PITCH = 2.54
COLS, ROWS = 61, 38
BOARD = (1 - 3.86 / PITCH, 1 - 3.07 / PITCH,
         COLS + 3.86 / PITCH, ROWS + 3.07 / PITCH)
MIN_BODY_GAP = 0.75
CONDITIONAL = ("R_SDA", "R_SCL")
Pad = tuple[int, int]
Box = tuple[float, float, float, float]


@dataclass
class Footprint:
    ref: str
    kind: str
    box: Box
    pads: dict[str, Pad]
    aliases: dict[str, str | None]

    @property
    def conditional(self):
        return self.ref in CONDITIONAL


@dataclass(frozen=True)
class Jumper:
    net: str
    start: str
    end: str
    bus: str | None = None


def centered(x, y, width_mm, height_mm):
    dx, dy = width_mm / (2 * PITCH), height_mm / (2 * PITCH)
    return (x - dx, y - dy, x + dx, y + dy)


def dual_row(col, row, gap, count):
    return {
        **{str(i + 1): (col, row + i) for i in range(count)},
        **{str(2 * count - i): (col + gap, row + i) for i in range(count)},
    }


def place():
    footprints = []

    def add(ref, kind, box, pads, aliases=None):
        if aliases is None:
            aliases = {p: f"{ref}.{p}" for p in pads}
        footprints.append(Footprint(ref, kind, box, pads, aliases))

    def header(ref, x, y, names=("1", "2")):
        pads = {name: (x + i, y) for i, name in enumerate(names)}
        add(ref, "header", centered(x + (len(names) - 1) / 2, y,
                                    len(names) * PITCH + 0.20, 4.0), pads)

    def axial(ref, x, y, span=3, width=8.0, height=4.0, names=("1", "2")):
        kind = "zener" if ref == "DZ0" else "axial"
        add(ref, kind, centered(x + span / 2, y, width, height),
            {names[0]: (x, y), names[1]: (x + span, y)})

    def cap(ref, x, y):
        add(ref, "capacitor", centered(x + 1, y, 5.5, 4.0),
            {"1": (x, y), "2": (x + 2, y)})

    def diode_pair(ref, upper, lower, x, y):
        pads = {
            **{f"L{i + 1}": (x, y + i) for i in range(4)},
            **{f"R{i + 1}": (x + 3, y + i) for i in range(4)},
        }
        aliases = {p: None for p in pads}
        aliases.update({"L1": upper + ".K", "R2": upper + ".A",
                        "L3": lower + ".A", "R4": lower + ".K"})
        add(ref, "DA-SOT23-3-X2", (x - 1, y - 1, x + 4, y + 4), pads, aliases)

    def opto(ref, x, y):
        pads = dual_row(x, y, 6, 4)
        aliases = {p: None for p in pads}
        aliases.update({"2": ref + ".1", "3": ref + ".3",
                        "6": ref + ".4", "7": ref + ".6"})
        add(ref, "IPC0142", centered(x + 3, y + 1.5, 25.40, 10.16), pads, aliases)

    j1_pads = {str(1 + 2 * i + j): (24 + i, 3 + j)
               for i in range(15) for j in range(2)}
    add("J1", "2×15 header", centered(31, 3.5, 40.0, 6.0), j1_pads)
    header("J5", 21, 7)
    header("J6", 40, 9, ("1", "2", "3"))
    header("U1", 8, 5, ("VDD", "GND", "SCL", "SDA", "ADDR", "ALRT",
                        "A0", "A1", "A2", "A3"))
    add("U2", "PA0005", centered(19.5, 19.5, 17.78, 20.32),
        dual_row(18, 16, 3, 8))
    axial("R_BLEED3", 24, 9)
    axial("R_BLEED5", 28, 9)
    cap("C_U1", 8, 7)
    cap("C_U2", 19, 25)
    cap("C_BULK", 24, 11)
    axial("R_SDA", 15, 2)
    axial("R_SCL", 15, 8)

    for channel, header_ref, y in [(0, "J2", 27), (1, "J3", 12),
                                   (2, "J7", 22), (3, "J8", 17)]:
        header(header_ref, 2, y)
        axial(f"RA{channel}", 5, y)
        axial(f"RB{channel}", 10, y)
        cap(f"CA{channel}", 10, y + 2)

    for channel, x, y in [(0, 16, 12), (1, 24, 13), (2, 24, 20), (3, 14, 25)]:
        axial(f"RC{channel}", x, y)
        axial(f"RD{channel}", x, y + 2)

    axial("RE0", 2, 31, 8, 16.0, 6.0, names=("2", "1"))
    axial("RR0", 11, 33)
    diode_pair("AD_BIAS", "DB0", "DN0", 5, 34)
    add("UB0", "TO-92", centered(13, 36, 6.0, 6.0),
        {str(i + 1): (12 + i, 36) for i in range(3)})
    axial("RF0", 16, 34, 4, 10.0, 4.0)
    axial("DZ0", 17, 37, 4, 9.0, 4.0, names=("A", "K"))

    for channel, header_ref, y in [(0, "J4", 11), (1, "J9", 21), (2, "J10", 31)]:
        header(header_ref, 59, y + 1)
        opto(f"UO{channel}", 34, y)
        diode_pair(f"AD_DS_DR{channel}", f"DS{channel}", f"DR{channel}", 45, y)
        diode_pair(f"AD_DG_DT{channel}", f"DG{channel}", f"DT{channel}", 53, y)
        axial(f"RP{channel}", 35, y + 6)
        axial(f"RS{channel}", 45, y + 6, 4, 10.0, 4.0)
        axial(f"RT{channel}", 50, y + 6, 8, 16.0, 6.0)

    for channel, x in enumerate((43, 48, 53, 58)):
        header(f"J{11 + channel}", x, 2)
        axial(f"RL{channel}", x, 4)
        axial(f"RK{channel}", x, 6)

    return footprints


GROUND_TAPS = {
    "G_H4": (24, 7),
    "G_FFC": (25, 7),
    "G_ADC": (26, 7),
    "G_DIVIDERS": (27, 7),
    "G_ANALOG_FIELD": (28, 7),
    "G_FUEL": (29, 7),
    "G_BRAKE": (30, 7),
    "G_DIG1": (31, 7),
    "G_DIG2": (32, 7),
    "G_LOGIC": (33, 7),
    "G_BLEEDS": (34, 7),
    "G_SWITCH": (35, 7),
    "G_BULK": (36, 7),
}
SUPPLY_TAPS = {
    "P_SWITCH_CTRL": (14, 9),
    "P_BULK": (15, 9),
    "P_SWITCH": (16, 9),
    "P_SCL": (17, 9),
    "P_SDA": (18, 9),
    "P_LOGIC": (19, 9),
    "P_ADC": (20, 9),
    "P_FFC": (21, 9),
    "P_FUEL": (22, 9),
    "P_BLEED": (23, 9),
}


def ends_for(netlist, footprints):
    parts = netlist["components"]
    pads = {}
    by_net = defaultdict(list)
    reserved = {}
    for fp in footprints:
        for pin, pad in fp.pads.items():
            endpoint = fp.aliases[pin]
            if endpoint is None:
                reserved[f"{fp.ref}.pad{pin}"] = pad
                continue
            ref, electrical_pin = endpoint.split(".")
            assert parts[ref]["fitted"], f"DNP device placed: {ref}"
            assert endpoint not in pads, f"Duplicate electrical pin {endpoint}"
            pads[endpoint] = pad
            net = parts[ref]["pins"][electrical_pin]
            by_net[net].append(endpoint)
    expected_pins = {f"{ref}.{pin}" for ref, part in parts.items()
                     if part["fitted"] for pin in part["pins"]}
    assert pads.keys() == expected_pins, "Electrical endpoint coverage mismatch"
    return pads, by_net, reserved


def wire_plan(pads, by_net):
    wires = []

    def chain(net, pins, bus=None):
        wires.extend(Jumper(net, start, end, bus) for start, end in zip(pins, pins[1:]))

    def local_chain(net, start, pins):
        """Lay out a short path through a group with its own power-entry tap."""
        remaining = set(pins) - {start}
        ordered = [start]
        while remaining:
            nearest = min(remaining, key=lambda pin: (dist(pads[ordered[-1]], pads[pin]), pin))
            ordered.append(nearest)
            remaining.remove(nearest)
        chain(net, ordered)

    chain("GND", list(GROUND_TAPS), bus="GND spine")
    chain("HOST_3V3", list(SUPPLY_TAPS), bus="3.3 V spine")
    groups = {
        "G_H4": ["J1.4", "J1.3"],
        "G_FFC": ["J5.2"],
        "G_ADC": ["U1.GND", "C_U1.2", "U1.ADDR", "RD1.2", "RD2.2", "RD3.2", "RD0.2"],
        "G_DIVIDERS": [f"{ref}{i}.2" for i in range(4) for ref in ("RB", "CA")],
        "G_ANALOG_FIELD": ["J7.2", "J8.2"],
        "G_FUEL": ["J2.2", "UB0.2", "DN0.A", "DZ0.A"],
        "G_BRAKE": ["J4.2", "DG0.A"],
        "G_DIG1": ["J9.2", "DG1.A"],
        "G_DIG2": ["J10.2", "DG2.A"],
        "G_LOGIC": ["J6.3", *(f"UO{i}.4" for i in range(3)),
                    *(f"J{i}.2" for i in range(11, 15))],
        "G_BLEEDS": ["R_BLEED3.2", "R_BLEED5.2"],
        "G_SWITCH": ["U2.4", "U2.5", "C_U2.2"],
        "G_BULK": ["C_BULK.2"],
    }
    # Carry clamp currents directly to their own field-return branch.
    for tap, pins in groups.items():
        if tap in {"G_H4", "G_FUEL", "G_BRAKE", "G_DIG1", "G_DIG2", "G_ADC", "G_SWITCH"}:
            chain("GND", [tap, *pins])
        else:
            local_chain("GND", tap, pins)

    chain("HOST_3V3", ["P_FFC", "J5.1"])
    chain("HOST_3V3", ["P_FUEL", "DB0.A"])
    chain("HOST_3V3", ["P_BLEED", "R_BLEED3.1"])
    chain("HOST_3V3", ["P_SDA", "R_SDA.1"])
    chain("HOST_3V3", ["P_SCL", "R_SCL.1"])
    chain("HOST_3V3", ["P_BULK", "C_BULK.1"])
    chain("HOST_3V3", ["P_ADC", "U1.VDD", "C_U1.1"])
    chain("HOST_3V3", ["P_SWITCH", "U2.13", "C_U2.1"])
    chain("HOST_3V3", ["P_SWITCH_CTRL", "U2.1", "U2.16", "U2.9", "U2.8"])
    local_chain("HOST_3V3", "P_LOGIC",
                [*(f"RP{i}.1" for i in range(3)), *(f"RL{i}.1" for i in range(4))])
    chain("HOST_5V", ["J1.1", "J1.2", "R_BLEED5.1", "DS0.A", "DS1.A", "DS2.A"])
    for net in ("SDA", "SCL"):
        j1 = "J1.25" if net == "SDA" else "J1.26"
        chain(net, [j1, f"U1.{net}", f"R_{net}.2"])

    explicit = {"GND", "HOST_3V3", "HOST_5V", "NC", "SDA", "SCL"}
    for net, pins in sorted(by_net.items()):
        if net not in explicit:
            start = min(pins, key=lambda pin: (pads[pin][0], pads[pin][1], pin))
            local_chain(net, start, pins)
    return wires, groups


def conditional(wire):
    for endpoint in (wire.start, wire.end):
        ref = endpoint.split(".")[0]
        if ref in CONDITIONAL:
            return ref
    return None


def verify(netlist, footprints, by_net, reserved, wires, ground_groups):
    tap_pads = list(GROUND_TAPS.values()) + list(SUPPLY_TAPS.values())
    occupied = [pad for fp in footprints for pad in fp.pads.values()] + tap_pads
    assert len(occupied) == len(set(occupied)), "Multiple leads in one physical hole"
    assert all(1 <= x <= COLS and 1 <= y <= ROWS for x, y in occupied)
    clearance = []
    lead_clearance = []

    def distance_between_boxes(a, b):
        ax0, ay0, ax1, ay1 = a
        bx0, by0, bx1, by1 = b
        return PITCH * hypot(max(0, ax0 - bx1, bx0 - ax1), max(0, ay0 - by1, by0 - ay1))

    for fp in footprints:
        x0, y0, x1, y1 = fp.box
        assert BOARD[0] < x0 < x1 < BOARD[2] and BOARD[1] < y0 < y1 < BOARD[3], fp.ref
        assert all(not (x0 <= x <= x1 and y0 <= y <= y1) for x, y in tap_pads), fp.ref
        axial_leads = []
        if fp.kind in ("axial", "zener"):
            (left, row), (right, _) = sorted(fp.pads.values())
            if left < x0:
                axial_leads.append((left, row, x0, row))
            if right > x1:
                axial_leads.append((x1, row, right, row))
        for other in footprints:
            if fp is other:
                continue
            for pin, (x, y) in other.pads.items():
                assert not (x0 <= x <= x1 and y0 <= y <= y1), (fp.ref, other.ref, pin)
            for lead in axial_leads:
                gap = distance_between_boxes(lead, other.box)
                assert gap >= MIN_BODY_GAP, f"{fp.ref} lead / {other.ref} body gap {gap:.2f} mm"
                lead_clearance.append((gap, fp.ref, other.ref))
    for a, b in combinations(footprints, 2):
        d = distance_between_boxes(a.box, b.box)
        assert d >= MIN_BODY_GAP, f"{a.ref} / {b.ref} body clearance {d:.2f} mm"
        clearance.append((d, a.ref, b.ref))
    for taps in (GROUND_TAPS, SUPPLY_TAPS):
        for a, b in zip(taps.values(), list(taps.values())[1:]):
            assert a[1] == b[1] and b[0] == a[0] + 1, "Spine must occupy consecutive pads"
    assert set(GROUND_TAPS) == set(ground_groups)
    assert sorted(pin for group in ground_groups.values() for pin in group) == sorted(by_net["GND"])
    expected = {pin: net for net, pins in by_net.items() for pin in pins}
    expected.update(dict.fromkeys(GROUND_TAPS, "GND"))
    expected.update(dict.fromkeys(SUPPLY_TAPS, "HOST_3V3"))
    expected.update(dict.fromkeys(reserved, "NC"))
    cases = {}
    for flags in product((False, True), repeat=len(CONDITIONAL)):
        installed = {ref for ref, fit in zip(CONDITIONAL, flags) if fit}
        active = {pin: net for pin, net in expected.items()
                  if pin.split(".")[0] not in CONDITIONAL or pin.split(".")[0] in installed}
        graph = {pin: set() for pin in active}
        cut_ends = Counter()
        wire_contacts = defaultdict(list)
        for wire in wires:
            if conditional(wire) and conditional(wire) not in installed:
                continue
            a, b = wire.start, wire.end
            assert active[a] == active[b] == wire.net and wire.net != "NC", wire
            assert a != b and b not in graph[a], f"Duplicate or loop jumper {wire}"
            graph[a].add(b)
            graph[b].add(a)
            for pin in (a, b):
                if wire.bus is None:
                    cut_ends[pin] += 1
                wire_contacts[pin].append(wire.bus)
        assert max(cut_ends.values()) <= 2, "Too many cut wire ends on one pad"
        assert max(sum(bus is None for bus in contacts) + len({bus for bus in contacts if bus})
                   for contacts in wire_contacts.values()) <= 2, "Too many conductors on one pad"
        for tap, endpoints in ground_groups.items():
            neighbors = graph[tap] - GROUND_TAPS.keys()
            assert len(neighbors) == 1
            seen = {tap}
            pending = list(neighbors)
            while pending:
                pin = pending.pop()
                if pin not in seen:
                    assert pin not in GROUND_TAPS
                    seen.add(pin)
                    pending.extend(graph[pin] - seen)
            assert seen == {tap, *endpoints}
        for net in set(active.values()):
            wanted = {pin for pin, name in active.items() if name == net}
            if net == "NC":
                assert all(not graph[pin] for pin in wanted), "NC has a wire"
                continue
            seen = set()
            pending = [min(wanted)]
            while pending:
                pin = pending.pop()
                if pin not in seen:
                    seen.add(pin)
                    pending.extend(graph[pin] - seen)
            assert seen == wanted, f"{net}: disconnected {wanted - seen}"
        label = "+".join(sorted(installed)) or "no carrier I²C pull-ups"
        cases[label] = {
            "insulated_jumpers": sum(wire.bus is None and
                                      (conditional(wire) is None or conditional(wire) in installed)
                                      for wire in wires),
            "max_cut_wire_ends_per_pad": max(cut_ends.values()),
            "max_conductors_per_pad": max(sum(bus is None for bus in contacts) +
                                          len({bus for bus in contacts if bus})
                                          for contacts in wire_contacts.values()),
            "connected_nets": len(set(active.values()) - {"NC"}),
            "isolated_nc_pads": sum(net == "NC" for net in active.values()),
        }
    gap, a, b = min(clearance)
    lead_gap, lead_ref, body_ref = min(lead_clearance)
    return {
        "boards": 1,
        "board": "Roth RE200-LF",
        "footprints_including_optional": len(footprints),
        "electrical_endpoints_including_optional_and_NC": len(occupied) - len(reserved) - len(tap_pads),
        "unassigned_adapter_pins": len(reserved),
        "distribution_taps": len(GROUND_TAPS) + len(SUPPLY_TAPS),
        "unfitted_bias_parts": sorted(ref for ref, p in netlist["components"].items()
                                     if not p["fitted"]),
        "minimum_component_body_gap_mm": round(gap, 2),
        "nearest_component_bodies": [a, b],
        "minimum_axial_lead_centerline_to_other_body_mm": round(lead_gap, 2),
        "nearest_axial_lead_and_body": [lead_ref, body_ref],
        "checked_minimum_body_gap_mm": MIN_BODY_GAP,
        "ground_branches": ground_groups,
        "population_checks": cases,
        "check_scope": "Net connectivity, modeled bodies, pad occupancy and conductor count. "
                       "No physical fit-up, soldering, wire dressing, or bench electrical test.",
    }


def pad_name(pad):
    return f"C{pad[0]:02}R{pad[1]:02}"


def encode_placement(netlist, footprints, pads, by_net, reserved, wires, checks):
    map_fp = {ep: fp.ref for fp in footprints for ep in fp.aliases.values() if ep is not None}
    return {
        "electrical_revision": netlist["revision"],
        "board": {"part": "Roth RE200-LF", "columns": COLS, "rows": ROWS,
                  "pitch_mm": PITCH, "hole_mm": 1.0, "pad_mm": 2.20,
                  "coord_system": "one-based [column,row] from component-face upper left"},
        "components": {
            ref: {"status": "fit" if part["fitted"] is True else part["fitted"] or "omit",
                  "pins": {pin: pads[f"{ref}.{pin}"] for pin in part["pins"]}
                  if part["fitted"] else {},
                  **({"footprint": map_fp[f"{ref}.{next(iter(part['pins']))}"]}
                     if part["fitted"] else {})}
            for ref, part in netlist["components"].items()
        },
        "footprints": {
            fp.ref: {"kind": fp.kind, "body_box_grid_coordinates": fp.box,
                     "pads": {p: {"at": xy, "electrical_pin": fp.aliases[p]}
                              for p, xy in fp.pads.items()}}
            for fp in footprints
        },
        "adapter_unused_pads": reserved,
        "electrical_nc_pads": {pin: pads[pin] for pin in by_net["NC"]},
        "distribution_taps": GROUND_TAPS | SUPPLY_TAPS,
        "wirelist": [
            {"id": wire_id(i), "net": wire.net, "from": wire.start, "from_pad": pads[wire.start],
             "to": wire.end, "to_pad": pads[wire.end],
             **({"continuous_conductor": wire.bus} if wire.bus else {}),
             **({"install_if_fitted": conditional(wire)} if conditional(wire) else {})}
            for i, wire in enumerate(wires, 1)
        ],
        "checks": checks,
    }


def wire_id(i):
    return f"W{i:03}"


def diagram(footprints, by_net, wires, solder=False):
    scale = 22
    origin_x, origin_y = 66, 104
    width, height = 1455, 1001
    fg, muted, border = "#162537", "#465a6b", "#618194"
    fill = {"header": "#d4e5fb", "2×15 header": "#d4e5fb",
            "axial": "#ffeed2", "zener": "#ffe2e5", "capacitor": "#d6ebff",
            "TO-92": "#e7dcfb", "PA0005": "#dcf1e5",
            "IPC0142": "#dcf1e5", "DA-SOT23-3-X2": "#d0eee4"}
    pin_net = {pin: net for net, pins in by_net.items() for pin in pins}
    pin_jumps = defaultdict(list)
    for i, wire in enumerate(wires, 1):
        pin_jumps[wire.start].append(wire_id(i))
        pin_jumps[wire.end].append(wire_id(i))

    def xy(point):
        col, row = point
        if solder:
            col = COLS + 1 - col
        return origin_x + (col - 1) * scale, origin_y + (row - 1) * scale

    def label(point, content, size=12, bold=False, color=fg, anchor="middle"):
        x, y = point
        weight = "700" if bold else "500"
        return (f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" '
                f'font-size="{size}" fill="{color}" font-weight="{weight}">'
                f'{html.escape(content)}</text>')

    def rect(box, color, stroke, radius=3, style=""):
        x0, y0 = xy(box[:2])
        x1, y1 = xy(box[2:])
        return (f'<rect x="{min(x0, x1):.2f}" y="{y0:.2f}" width="{abs(x1 - x0):.2f}" '
                f'height="{y1-y0:.2f}" rx="{radius}" fill="{color}" '
                f'stroke="{stroke}" {style}/>')

    def line(a, b, color, width=1):
        x0, y0 = xy(a)
        x1, y1 = xy(b)
        return (f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" '
                f'y2="{y1:.2f}" stroke="{color}" stroke-width="{width}"/>')

    def marker(pad, title, color, shape="circle"):
        x, y = xy(pad)
        if shape == "square":
            shape_svg = (f'<rect x="{x-4.5:.2f}" y="{y-4.5:.2f}" width="9" height="9" '
                         f'rx="0.7" fill="{color}" stroke="{fg}"/>')
        elif shape == "nc":
            shape_svg = (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.9" fill="#f6f7f8" '
                         f'stroke="#727b84"/><path d="M{x-2:.2f} {y-2:.2f}l4 4 m0 -4l-4 4" '
                         f'stroke="#727b84" stroke-width="0.9"/>')
        else:
            shape_svg = (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.15" fill="{color}" '
                         f'stroke="{fg}"/>')
        return f'<g><title>{html.escape(title)}</title>{shape_svg}</g>'

    title = "Solder face • horizontal mirror" if solder else "Component face • parts up"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="Arial, sans-serif" '
        'role="img" aria-labelledby="title desc">',
        f'<title id="title">P4 sensor carrier Rev B • {title}</title>',
        '<desc id="desc">Grid guide for isolated pads on a Roth RE200-LF perfboard. '
        'Coordinates are fixed to the component face. Hover on an occupied pad for its '
        'electrical pin, net and wire identifiers. See assembly.md for exact jumper endpoints.</desc>',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        label((28, 34), "P4 sensor carrier • Rev B perfboard", 27, True, anchor="start"),
        label((28, 58), f"{title}  |  61 columns × 38 rows at 2.54 mm", 16,
              color=muted, anchor="start"),
        rect(BOARD, "#f8f4e9" if solder else "#faf9f4", border, 5),
    ]
    holes = []
    for col in range(1, COLS + 1):
        x, _ = xy((col, 1))
        out.append(label((x, 77), f"{col:02}", 10, col % 5 == 0, muted))
        out.append(label((x, 956), f"{col:02}", 10, col % 5 == 0, muted))
        for row in range(1, ROWS + 1):
            _, y = xy((1, row))
            holes.append(f'M{x:.0f} {y:.0f}h0.01')
    out.append(f'<path d="{" ".join(holes)}" fill="none" stroke="#b8b5ac" '
               'stroke-width="2.6" stroke-linecap="round"/>')
    for row in range(1, ROWS + 1):
        _, y = xy((1, row))
        for x in (19, 1436):
            out.append(label((x, y + 3.7), f"{row:02}", 10, row % 5 == 0, muted))

    for fp in footprints:
        contents = list(fp.aliases.values())
        box = fp.box
        opacity = 'stroke-dasharray="4 3"' if fp.conditional or solder else ""
        out.append(rect(box, "#fbfaf5" if solder else fill[fp.kind], border, style=opacity))
        if fp.kind in ("axial", "zener"):
            a, b = fp.pads.values()
            out.append(line(a, b, "#8a735e"))
        ref_x, ref_y = xy(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2))
        if fp.kind in ("header", "2×15 header"):
            y = ref_y + (14 if fp.kind == "header" else 51)
            out.append(label((ref_x, y), "U1 header" if fp.ref == "U1" else fp.ref, 13, True))
        elif fp.kind == "DA-SOT23-3-X2":
            refs = list(dict.fromkeys(v.split(".")[0] for v in contents if v))
            out.append(label((ref_x, ref_y - 11), refs[0], 13, True))
            out.append(label((ref_x, ref_y + 24), refs[1], 13, True))
        else:
            if fp.kind == "TO-92":
                out.append(line((box[0] + .25, box[1] + .15), (box[2] - .25, box[1] + .15), border, 2))
            y = ref_y - 6 if fp.kind in ("axial", "zener", "capacitor", "TO-92") else ref_y + 4
            out.append(label((ref_x, y), fp.ref, 12, True))

    for fp in footprints:
        for pin, pad in fp.pads.items():
            ep = fp.aliases[pin]
            net = pin_net[ep] if ep else "NC"
            visible = ep or f"{fp.ref}.pad{pin}"
            acts = ", ".join(pin_jumps[ep]) if ep and pin_jumps[ep] else "no jumper"
            tip = f"{pad_name(pad)} • {visible} • {net} • {acts}"
            if fp.conditional:
                tip += " • optional"
            is_index = pin in ("1", "VDD", "K") or (fp.ref.startswith("AD_") and pin == "L1")
            if fp.kind == "IPC0142" and pin == "2":
                is_index = True
            mark = "nc" if net == "NC" else "square" if is_index else "circle"
            color = ("#fff" if fp.conditional else "#eaa853" if net == "HOST_5V" else
                     "#a170ce" if net == "HOST_3V3" else "#85a1b8" if net == "GND" else "#57b08b")
            out.append(marker(pad, tip, color, mark))
            x, y = xy(pad)
            if fp.kind in ("header", "2×15 header"):
                offset = 17 if fp.ref == "J1" and int(pin) % 2 == 0 else -9
                out.append(label((x, y + offset), pin, 7 if fp.ref == "U1" else 9, True))
            elif fp.kind in ("zener", "TO-92"):
                out.append(label((x, y + 15), pin, 9, True))
            elif fp.kind == "DA-SOT23-3-X2" and ep:
                out.append(label((x, y - 7), ep[-1], 10, True))
            elif fp.kind in ("PA0005", "IPC0142"):
                out.append(label((x, y - 7), pin, 9, True))
    for taps, color, name in ((GROUND_TAPS, "#85a1b8", "GND spine"),
                              (SUPPLY_TAPS, "#a170ce", "3.3 V spine")):
        tap_pads = list(taps.values())
        out.append(line(tap_pads[0], tap_pads[-1], color, 3))
        for pin, pad in taps.items():
            tip = f"{pad_name(pad)} • {pin} • " + ", ".join(pin_jumps[pin])
            x, y = xy(pad)
            out.append(marker(pad, tip, color, "square"))
            out.append(label((x, y - 7), str(pad[0]), 9, True))
        a, b = tap_pads[0], tap_pads[-1]
        x, y = xy(((a[0] + b[0]) / 2, a[1]))
        out.append(label((x, y + 17), name, 11, True))

    out.extend([
        label((28, 981), "Pin 1 / indexed pad = square   •   NC = ×   •   "
                         "Purple = 3.3 V   •   Amber = 5 V   •   Slate = ground   •   "
                         "Horizontal bars = underside distribution spines", 13, anchor="start"),
        "</svg>",
    ])
    return "\n".join(out) + "\n"


ASSEMBLY_INTRO = """# Rev B perfboard assembly

Use one Roth RE200-LF with 61 columns and 38 rows at 2.54 mm pitch. Populate the
component face and solder on the isolated copper pads on the back. Use the part
numbers in [PARTS.md](../PARTS.md) and the [Rev B electrical design](../README.md).

- [Interactive wire-by-wire viewer](viewer.html)
- [Component-face placement](component-view.svg)
- [Solder-face pad map](solder-view.svg)
- [Machine-readable placement and jumper list](placement.json)
- [Placement and connectivity check results](checks.json)

This guide covers assembly of a controlled bench prototype. Check mechanical
fit and perform the [electrical qualification](../README.md#bench-qualification-before-vehicle-use)
before connecting the carrier to the display or vehicle.

## Mark the board and dry-fit the parts

1. With the blank component face up, choose a long edge as the top. Count every
   grid hole, starting with **C01R01 at upper left**. Mark this location on both
   faces and double-mark C61R01 at upper right on the component side. The
   solder view flips left and right. C01R01 appears at upper right on that view.
   Keep your added marks through the build and use these coordinates instead
   of the board's printed numbering.
2. Use the outlines to verify the purchased part bodies and all leads before
   soldering. Fit the carrier in mechanically supported, insulated edge clips
   with access for all cable plugs and at least 10 mm under the copper face for
   jumpers and strain relief. Keep top access for mating and for airflow around
   RE0 and RT0–RT2. Fit these four 2 W resistors on formed leads with at least
   4 mm under their bodies. Keep adjacent insulation clear of their hot bodies.
3. Populate the assembled semiconductor adapters and the remaining components
   from the placement table. Leave all 21 optional bias parts off. Leave R_SDA
   and R_SCL off until the breakout's effective pull-up on each line is known.
   When a resistor is needed, install its two marked wires as well as the resistor.
4. The J1 carrier header is vertical male. Mate it through a female-ended,
   pin-for-pin cable to the P4 H4 header. On this board J1 odd pins occupy R03,
   even pins R04, and both rows count from C24 toward C38 on the component face.
   These selected connectors are unkeyed bench connections, not reverse-proof.
   With the cable off both boards, meter all 30 contacts N-to-N and check for
   shorts between different contacts. Mark pin 1 at both ends. Before every
   power-up verify the orientation, full seating of both rows and no row offset;
   then retain the cable against movement. On the official 4D rear view with USB
   connectors along the top, H4 pin 1 is bottom right, pin 2 bottom left; odd
   pins rise up the right column. Check IO2/IO3 beside top pins 29/30 and
   IO6/IO14 beside pins 27/28 on the actual module. Do not transfer this
   orientation to the carrier drawing: its orientation is defined above.
   Independently verify J5 from user FFC
   20/21. These are display supply taps. Do not attach a second supply while
   the display is connected.
5. Fit the small vertical headers on the component face. Label each connector
   and the pin 1 end on the board and cable. The specified plugs are unkeyed;
   inspect their orientation before power and use strain relief. Keep J5 power
   separately labelled and retained so it is not swapped with a field plug. The U1 location is a 1×10 header for a short wired
   harness to the separately supported ADS1115 module. Its pad names specify the
   harness conductors. Confirm the module's own pinout and actual VDD before
   attaching it. Leave ALRT open. The J3 return remains unconnected.

## Fit and inspect the semiconductor adapters

Orient the adapters by their pad pattern, **as seen on the component face**.
Build and check each on the bench before installing it. Touch the meter probes
to the actual semiconductor lead and corresponding adapter post, and check
neighboring posts for bridges. Leave every reserved post unwired.

For Artekit use two Harwin M20-9990446 strips per adapter (14 strips total).
The plastic collars sit BETWEEN adapter and perfboard: short 3 mm tails point
UP through the adapter and solder on its component face; long 6.1 mm posts
point DOWN through the perfboard. Do not try to pass the short tails through
both boards. Trim excess below the perfboard only after soldering, leaving
about 1.5–2 mm for the lap joints. See PARTS.md for the separate adapter methods.

Order PA0005 and IPC0142 with “Unassembled, Pins Included” and “Machine Pin”
(MPH100IMP40M-G-V-SM). Solder the IC first. Cut those surface-mount header
strips to length and solder them to the adapter's bottom pads using the supplied
spacing jig. Check the assembled tails in unused perfboard holes at the
specified row spacing. [Chip Quik pin assembly instructions](https://www.proto-advantage.com/store/datasheets/AN0002.pdf)

- **U2, PA0005** — Pin 1 is C18R16. Left pins 1–8 run down. Right pins 16–9 run
  down. IC pins match adapter pins by number. Leave pin 12 unwired.
- **UO0–UO2, IPC0142** — Place the TLP383 GB rank on the middle two pairs of
  SOP pads with pin 1 on adapter pad 2. Install with adapter post 1 upper left.
  TLP383 pins 1 (LED anode), 3 (LED cathode), 4 (emitter) and 6 (collector)
  map to adapter posts 2, 3, 6 and 7. Keep posts 1, 4, 5 and 8 unwired.
- **DA-SOT23-3-X2** — Orient each board so the lone pad of the upper SOT23
  site is at left and the lone pad of the lower site is at right. Use the
  manufacturer's *Connections diagram (top view)* to confirm this orientation.
  Install each BAS116/BAT54 with pin 3 on that site's lone pad. The upper
  device is K at L1 and A at R2. The lower device is A at L3 and K at R4.
  Here L/R denote the component-face posts, numbered 1–4 downward. The
  tables list the two electrical designators assigned to each adapter.
- **UB0, TO-92** — Flat face toward the board's top edge, pins 1–2–3
  left to right at C12R36–C14R36. Form the leads for the 2.54 mm grid without
  loading the package. Verify against the TLVH431AILPR package drawing.
- **DZ0, axial Zener** — Install the cathode band at C21R37. Its anode is C17R37.

## Wire the solder face

1. Make the two distribution spines first. Each marked spine is one solid
   24 AWG tinned copper conductor laid straight across its listed row of pads.
   Solder it at every named tap, with the ends formed into its two end holes.
   Each subsection in the jumper list describes neighboring contacts on that
   same conductor. Keep the spine in its row and clear of every other pad.
   Use only one branch jumper at any spine tap.
2. Use insulated 26 AWG wire for the rail and ground branches and insulated
   28 AWG wire for other jumpers. Dress the wires to the named endpoints on the
   solder face, with only enough stripped wire for each joint. Lap-solder wire
   ends to the pad and exposed lead. Do not insert a jumper through a hole
   occupied by a component lead. At each component pad there are at most
   two jumper ends. Keep bare ends and solder clear of neighboring copper
   pads, whose nominal edge-to-edge gap is 0.34 mm. Cover each spine after
   continuity checks with insulating tape rated for the enclosure temperature.
   Keep all wire crossings insulated. Support the finished wiring so neither
   a harness pull nor a wire bundle can lift a solder pad.
3. Use the ground branches as listed. The fuel shunt, each vehicle switch
   clamp, the analog field returns, divider returns, the ADC and the switch
   decoupler each have separate connections to the entry spine. The ADC module
   ground enters only through U1.GND in the harness. Keep the field signal and
   its return together where practical. Run the U1 I²C wires short and together
   with a ground conductor, away from the fuel/shunt and vehicle switch wiring.
4. Before applying power, inspect every joint and check each listed net end
   to end with a meter. Meter between adjacent pads and across the rails for
   shorts, accounting for circuit elements that intentionally connect different
   nets. Check every NC in the placement file and the absence of continuity
   between J3/2 and the ground spine. Confirm all four pairs of MAX4712 NO
   and COM pins and the diode polarities against the electrical netlist.
   Isolate the bench fixture from the P4, ECU and vehicle harness during
   the initial [electrical checks](../README.md#bench-qualification-before-vehicle-use).

Before soldering a pad that takes two wires, locate both wire IDs and prepare
both ends. Complete and inspect that joint once, rather than repeatedly heating
it later. Work through one net at a time and continuity-test it before laying
another bundle over it. The wire lines in the viewer identify endpoints; dress
insulated runs around exposed joints. Do not add bare cross-board shortcuts.

## Manufacturer drawings

- [4D rear-view pin-1 landmarks](https://resources.4dsystems.com.au/datasheets/esp32p4/img/ESP32-P4-Layout.webp)
- [Roth RE200-LF board geometry](https://www.roth-elektronik.com/pdf/en_RE200-LF.pdf)
- [Proto Advantage PA0005](https://www.proto-advantage.com/store/datasheets/PA0005.pdf)
- [Chip Quik IPC0142](https://www.chipquik.com/datasheets/IPC0142.pdf)
- [Artekit DA-SOT23-3-X2](https://www.artekit.eu/resources/da-sot23-3-x2/doc/DA-SOT23-3-X2.pdf)
- [Toshiba TLP383 pin and land pattern](https://toshiba.semicon-storage.com/info/docget.jsp?did=28831&prodName=TLP383)
- [TI TLVH431AILPR package drawing](https://www.ti.com/lit/ds/symlink/tlvh431a.pdf)
"""


def assembly(netlist, footprints, pads, wires):
    refs = {ep: fp.ref for fp in footprints for ep in fp.aliases.values() if ep}
    lines = [ASSEMBLY_INTRO, "## Component placement", "",
             "Each entry gives electrical pin, fixed grid coordinate and net. Pad names",
             "follow the electrical netlist. See the physical pad tables for adapter IDs.",
             "", "| Part | Implementation | Pin → hole (net) |", "|---|---|---|"]
    for ref, component in netlist["components"].items():
        if not component["fitted"]:
            continue
        pins = []
        for pin, net in component["pins"].items():
            endpoint = f"{ref}.{pin}"
            pins.append(f"`{pin}` → `{pad_name(pads[endpoint])}` ({net})")
        fp_ref = refs[endpoint]
        implementation = component["value"]
        if ref == "J1":
            implementation = "Carrier 2×15 male, cable to P4 H4"
        elif ref == "U1":
            implementation = "1×10 header to wired ADS1115 module"
        elif fp_ref != ref:
            implementation += f" on {fp_ref}"
        if ref in CONDITIONAL:
            implementation += " if required"
        lines.append(f"| {ref} | {implementation} | {'<br>'.join(pins)} |")

    omitted = [ref for ref, part in netlist["components"].items() if not part["fitted"]]
    lines.extend(["", "Omit " + ", ".join(f"`{ref}`" for ref in omitted) + ".", "",
                  "## Adapter posts", "",
                  "These post numbers follow the component face. All NC posts remain unwired.",
                  "", "| Adapter | Physical post → hole (electrical pin) |", "|---|---|"])
    for fp in footprints:
        if fp.kind in {"PA0005", "IPC0142", "DA-SOT23-3-X2"}:
            pin_table = "<br>".join(f"`{pin}` → `{pad_name(pad)}` ({fp.aliases[pin] or 'NC'})"
                                   for pin, pad in fp.pads.items())
            lines.append(f"| {fp.ref} ({fp.kind}) | {pin_table} |")

    lines.extend(["", "## Jumper list", "",
                  "Coordinates match on both faces. The two named spines are continuous",
                  "conductors. Each other row is one separate insulated jumper. Endpoints",
                  "are unordered for soldering. Conditional wires are installed only with",
                  "their corresponding pull-up resistors.", "",
                  "| Wire | Net | First endpoint | Second endpoint | Install |",
                  "|---|---|---|---|---|"])
    for i, wire in enumerate(wires, 1):
        option = conditional(wire)
        install = wire.bus or (f"Only with {option}" if option else "Always")
        a, b = (f"`{pad_name(pads[pin])}` {pin}" for pin in (wire.start, wire.end))
        lines.append(f"| {wire_id(i)} | {wire.net} | {a} | {b} | {install} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated files are up to date")
    args = parser.parse_args()
    netlist = json.loads((CARRIER / "netlist.json").read_text())
    assert netlist["revision"] == "B", "Placement is tied to Rev B"
    footprints = place()
    pads, by_net, reserved = ends_for(netlist, footprints)
    pads.update(GROUND_TAPS)
    pads.update(SUPPLY_TAPS)
    wires, ground_groups = wire_plan(pads, by_net)
    checks = verify(netlist, footprints, by_net, reserved, wires, ground_groups)
    placement = encode_placement(netlist, footprints, pads, by_net, reserved, wires, checks)
    artifacts = {
        "placement.json": json.dumps(placement, indent=2, ensure_ascii=False) + "\n",
        "checks.json": json.dumps(checks, indent=2, ensure_ascii=False) + "\n",
        "component-view.svg": diagram(footprints, by_net, wires),
        "solder-view.svg": diagram(footprints, by_net, wires, solder=True),
        "assembly.md": assembly(netlist, footprints, pads, wires),
    }
    stale = []
    for name, contents in artifacts.items():
        path = OUT / name
        if args.check:
            if not path.exists() or path.read_text() != contents:
                stale.append(name)
        else:
            OUT.mkdir(exist_ok=True)
            path.write_text(contents)
    if stale:
        parser.exit(1, "Generated files are stale: " + ", ".join(stale) + "\n")
    print(f"Rev B perfboard verified: {len(artifacts)} files, {len(wires)} wire list entries.")


if __name__ == "__main__":
    main()
