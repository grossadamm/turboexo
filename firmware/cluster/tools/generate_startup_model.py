#!/usr/bin/env python3
"""Write ui/startup_model.hpp, the Exocet line model drawn at startup.

Millimetres. x runs forward from the front axle, y to the car's left from the
centreline and z up from the ground. Points entered with scan() were read from
the 18 December 2026 scans (docs/scans/2026-12-18/master30: Vehicle.ply and
Body scan 01) in the vehicle axes of scan-handoff/centerline.csv. Everything
behind the firewall is proportioned from photos/received-2026-12-18 and the
2,265 mm Miata wheelbase, and is not a measurement. The front wing is the
planned part, drawn on the scanned bracket position.
"""
import argparse
import math
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "ui" / "startup_model.hpp"

TUBE, EDGE, WING, GOLD, FIN, DIM, SPRING = range(7)
BODY, VOID, GLASS, PANEL, AERO, SEAT = range(6)

points = {}
strokes = []  # (style, a, b)
facets = []  # (kind, [names], edge mask)


def scan(X, Y, Z):
    """Vehicle-axis scan coordinates to model coordinates."""
    return (X - 670, Y - 40, Z + 780)


def P(name, x, y, z, *, mirror=True):
    if name in points or (mirror and y and name + "~" in points):
        raise ValueError(f"Duplicate startup model point: {name}")
    points[name] = (round(x), round(y), round(z))
    if mirror and y:
        points[name + "~"] = (round(x), -round(y), round(z))
    return name


def other(name):
    return name[:-1] if name.endswith("~") else name + "~" if name + "~" in points else name


def path(style, *names, mirror=True):
    for a, b in zip(names, names[1:]):
        strokes.append((style, a, b))
        if mirror and (other(a), other(b)) != (a, b):
            strokes.append((style, other(a), other(b)))


def parts(a, b):
    """Pieces of about 170 mm, so that each sorts and lights on its own."""
    return max(1, min(8, math.ceil(math.dist(points[a], points[b]) / 170)))


def face(kind, *names, edges=None, mirror=True):
    mask = (1 << len(names)) - 1 if edges is None else edges
    facets.append((kind, list(names), mask))
    if mirror and [other(n) for n in names] != list(names):
        facets.append((kind, [other(n) for n in names], mask))


# Nose, from the installed-body scan.
P("T", *scan(1365, 40, -245))  # leading point
P("B", *scan(1300, 355, -285))  # leading-edge corner
P("C", *scan(960, 505, -235))  # shoulder at the rear of the nose
P("Hc", *scan(1270, 40, -180))
P("Hr", *scan(1265, 230, -130))  # hood ridge
P("Hc2", *scan(1000, 40, -75))
P("Hr2", *scan(1000, 255, -70))
P("Uc", *scan(1255, 40, -315))  # mouth
P("Ut", *scan(1255, 340, -320))
P("Ub", *scan(1250, 325, -480))
P("Lf", *scan(1300, 420, -505))  # lower lip
P("Lb", *scan(1285, 330, -590))
P("D", *scan(985, 440, -590))
face(BODY, "T", "B", "Hr", "Hc", edges=0b0111)
face(BODY, "Hc", "Hr", "Hr2", "Hc2", edges=0b0010)
face(BODY, "Hr", "B", "C", "Hr2", edges=0b0011)
face(BODY, "T", "Uc", "Ut", "B", edges=0b0110)
face(BODY, "B", "Ut", "Ub", "Lf", edges=0b1010)
face(BODY, "B", "Lf", "D", "C", edges=0b0111)
face(BODY, "Lf", "Ub", "Ub~", "Lf~", edges=0b1010, mirror=False)
face(BODY, "Lf", "Lf~", "Lb~", "Lb", edges=0b1111, mirror=False)
face(BODY, "Lf", "Lb", "D", edges=0b010)
face(VOID, "Ut", "Ut~", "Ub~", "Ub", edges=0, mirror=False)
# Intercooler core seen through the mouth, from the vehicle scan.
for i in range(6):
    z = -470 + 28 * i
    a = P(f"I{i}", *scan(1215, 250, z))
    path(FIN, a, other(a), mirror=False)

# Hood behind the scanned nose, from photos.
P("Hc3", -690, 0, 835)
P("Hr3", -690, 330, 830)
P("S", *scan(0, 640, 0))  # scuttle node on the scanned top rail
face(BODY, "Hc2", "Hr2", "Hr3", "Hc3", edges=0b0110)
face(BODY, "Hr2", "C", "S", "Hr3", edges=0b0110)
P("Wb", -700, 570, 815)
P("Wt", -880, 540, 1040)
face(GLASS, "Wb", "Wb~", "Wt~", "Wt", mirror=False)

# Frame. The top rail ahead of the scuttle and the footwell floor height are
# scanned. Behind the scuttle the three side rails, the cage and the rear box
# follow the side photos B11 and B28 and the rear photos B04, B05 and B30.

P("FB", *scan(1140, 380, -490))
P("Wa", -100, 479, 686)  # on the top rail
P("W1", -1180, 660, 719)  # waist rail: one straight fall from scuttle to tail
P("W2", -1680, 670, 657)
P("MH", -2000, 600, 617)  # main hoop leg, just ahead of the rear tyre
P("RE", -2410, 480, 565)  # the rails meet behind the rear axle
P("Mf", 120, 420, 470)  # middle rail, level
P("Mw", -100, 482, 463)
P("M0", -465, 585, 455)
P("Ms", -690, 615, 458)
P("M1", -945, 650, 460)
P("M2", -1410, 685, 462)
P("M4", -2000, 600, 468)
P("Y1", -690, 565, 240)  # belly rail, swept up to the middle rail in front
P("Y2", -1130, 600, 215)
P("Y3", -1580, 610, 215)
P("Y4", -2000, 560, 250)
P("L1", -150, 410, 290)
# The front hoop is inside the nose; draw the frame from where it emerges.
P("Fl", 300, 359, 279)
P("Fn", 300, 381, 406)
# With the body on, a black panel closes the bay under the middle rail.
face(PANEL, "M0", "Ms", "Y1", edges=0)
face(PANEL, "Ms", "M1", "Y2", "Y1", edges=0)
face(PANEL, "M1", "M2", "Y3", "Y2", edges=0)
face(PANEL, "M2", "M4", "Y4", "Y3", edges=0)
path(TUBE, "M0", "Y1", "Y2", "Y3", "Y4", "RE")
path(TUBE, "Mf", "Mw", "M0", "Ms", "M1", "M2", "M4", "RE")
path(TUBE, "M0", "S", "M1", "W1", "M2", "W2", "M4")
path(TUBE, "S", "Ms", "Y1", "L1", "Fl")
path(TUBE, "Fl", "Fn", "Wa", "Mw")
path(TUBE, "Wa", "S", "W1", "W2", "MH", "RE")
# Cage: an upright main hoop behind the seat with an X and a harness bar, a
# flat roof, long raked A-pillars, and two stays a side down to the tail.
P("Hb", -2000, 597, 905)  # harness bar height
P("Hk", -2000, 565, 1215)
P("Ht", -2000, 480, 1290)
P("Rf", -1255, 480, 1290)
P("Ra", -1180, 500, 1250)
path(TUBE, "Y4", "M4", "MH", "Hb", "Hk", "Ht", "Rf", "Ra", "S")
for a in ("Ht", "Rf", "Hb", "RE"):  # the dash bar is under the scuttle
    path(TUBE, a, other(a), mirror=False)
# Inboard roof bars visible in B30.
P("RoofRear", -2000, 160, 1290)
P("RoofFront", -1255, 160, 1290)
path(TUBE, "RoofRear", "RoofFront")
# Close the floor and lower rear bulkhead behind the seat.
face(PANEL, "Y4", "Y4~", "Y1~", "Y1", edges=0, mirror=False)
face(PANEL, "Y4", "Y4~", "MH~", "MH", edges=0, mirror=False)
path(TUBE, "MH", "Hk~", mirror=False)
path(TUBE, "MH~", "Hk", mirror=False)
path(TUBE, "Hb", "W2")  # runs on down to the middle rail
path(TUBE, "Ht", "RE")
path(TUBE, "Hb", "RE")
RAIL = ["RE", "MH", "Hb", "Hk", "Ht", "Rf", "Ra", "S", "Wa"]
# Black box behind the hoop, inside the stays.
P("X1", -2060, 440, 860)
P("X2", -2610, 440, 860)
P("X3", -2750, 440, 770)
P("X4", -2750, 440, 450)
P("X5", -2060, 440, 450)
face(BODY, "X1", "X1~", "X2~", "X2", edges=0b1010, mirror=False)
face(BODY, "X2", "X2~", "X3~", "X3", edges=0b1010, mirror=False)
face(BODY, "X3", "X3~", "X4~", "X4", edges=0b1111, mirror=False)
face(BODY, "X1", "X2", "X3", "X4", "X5", edges=0b01111)

# Seat and wheel on the driver's side.
seat = [(-1650, 120, 330), (-1650, 540, 330), (-1740, 560, 840),
        (-1790, 460, 1150), (-1790, 200, 1150), (-1740, 100, 840)]
for i, p in enumerate(seat):
    P(f"Q{i}", *p, mirror=False)
face(SEAT, *[f"Q{i}" for i in range(6)], mirror=False)
P("Q6", -1320, 150, 395, mirror=False)
P("Q7", -1320, 510, 395, mirror=False)
face(SEAT, "Q0", "Q1", "Q7", "Q6", mirror=False)
P("Sc", -800, 330, 830, mirror=False)
P("Sh", -1275, 330, 925, mirror=False)
path(DIM, "Sc", "Sh", mirror=False)
for i in range(12):
    a = math.tau * i / 12
    P(f"O{i}", -1290 + 56 * math.cos(a), 330 + 165 * math.sin(a),
      930 + 155 * math.cos(a), mirror=False)
for i in range(12):
    path(DIM, f"O{i}", f"O{(i + 1) % 12}", mirror=False)

# Front suspension, with the spring on the scanned coilover line.
P("Bl", 0, 640, 215)
P("Bu", -10, 620, 470)
P("Al", 130, 400, 255)
P("Ar", -160, 412, 250)
P("Au", 100, 440, 500)
P("Av", -120, 465, 520)
P("St", *scan(640, 520, -160))
path(DIM, "Al", "Bl", "Ar")
path(DIM, "Au", "Bu", "Av")
path(SPRING, "St", "Bl")

# Lamp brackets, rear wing on its plates, and the planned front wing.
P("Hm", 180, 419, 640)
P("Hl", 180, 550, 770)
path(DIM, "Hm", "Hl")
P("G1", -2960, 740, 1095)
P("G2", -2700, 740, 1120)
face(AERO, "G1", "G2", "G2~", "G1~", mirror=False)
P("E1", -2985, 740, 1010)
P("E2", -2675, 740, 1010)
P("E3", -2675, 740, 1180)
P("E4", -2985, 740, 1180)
face(AERO, "E1", "E2", "E3", "E4")
P("U2", -2680, 480, 900)
P("U3", -2830, 480, 1105)
P("U1", -2710, 480, 1105)
face(AERO, "RE", "U1", "U3", "U2", edges=0)
path(WING, "RE", "U1", "U3", "U2", "RE")
P("J1", 960, 760, 118)
P("J2", 720, 760, 136)
face(AERO, "J1", "J1~", "J2~", "J2", mirror=False)
P("N1", 1000, 760, 62)
P("N2", 690, 760, 62)
P("N3", 690, 760, 250)
P("N4", 960, 760, 205)
face(AERO, "N1", "N2", "N3", "N4")
P("Mount1", *scan(1210, 370, -560))
P("Mount2", *scan(1440, 370, -655))
path(WING, "FB", "Mount1", "Mount2")

WHEELS = [(0, 710), (0, -710), (-2265, 722), (-2265, -722)]
LAMPS = [points["Hl"], points["Hl~"]]


def render():
    names = list(points)
    index = {n: i for i, n in enumerate(names)}
    if len(names) > 255:
        sys.exit("point indices no longer fit in a byte")
    out = [
        "// Generated by tools/generate_startup_model.py. Do not edit.",
        "#pragma once",
        "",
        "#include <cstdint>",
        "",
        "namespace cluster::intro::model {",
        "enum Style : uint8_t { Tube, Edge, Wing, Gold, Fin, Dim, Spring };",
        "enum Kind : uint8_t { Body, Void, Glass, Panel, Aero, Seat };",
        "struct Vec {",
        "  int16_t x, y, z;",
        "};",
        "struct Stroke {",
        "  uint8_t style, a, b, parts;",
        "};",
        "struct Facet {",
        "  uint8_t kind, first, count, edges;",
        "};",
        "constexpr Vec points[] = {",
    ]
    out += [f"    {{{x}, {y}, {z}}}," for x, y, z in points.values()]
    out += ["};", "constexpr Stroke strokes[] = {"]
    out += [f"    {{{s}, {index[a]}, {index[b]}, {parts(a, b)}}}," for s, a, b in strokes]
    out += ["};", "constexpr uint8_t corners[] = {"]
    first, rows = 0, []
    for kind, ring, mask in facets:
        out.append("    " + ", ".join(str(index[n]) for n in ring) + ",")
        rows.append(f"    {{{kind}, {first}, {len(ring)}, {mask}}},")
        first += len(ring)
    if first > 255:
        sys.exit("facet corners no longer fit in a byte")
    out += ["};", "constexpr Facet facets[] = {"] + rows
    pieces = sum(parts(a, b) for _, a, b in strokes)
    out += ["};", f"constexpr int pieces = {pieces}; // sum of Stroke::parts",
            "// The near-side cage line that opens into the instrument.",
            "constexpr uint8_t rail[] = {" + ", ".join(str(index[n + "~"]) for n in RAIL) + "};",
            "constexpr int16_t wheels[][2] = {" + ", ".join(f"{{{x}, {y}}}" for x, y in WHEELS) + "};",
            "constexpr Vec lamps[] = {" + ", ".join(f"{{{x}, {y}, {z}}}" for x, y, z in LAMPS) + "};",
            "} // namespace cluster::intro::model", ""]
    return "\n".join(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the header is stale")
    args = parser.parse_args()
    text = render()
    if args.check:
        if not OUT.exists() or OUT.read_text() != text:
            sys.exit(f"{OUT} is stale; run {Path(__file__).name}")
    else:
        OUT.write_text(text)
