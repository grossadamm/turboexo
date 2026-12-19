from wall import *
import base64, json

from rib import folded_panel, c76, c77
from extension import extend, c78, q

parts = folded_panel()
parts.update(extend(parts["GreenFace"]))
for key, part in parts.items():
    add(key, part, [78, 120, 68] if key != "GreenFold" else [54, 87, 49])
green = tm.Scene()
for key, part in parts.items():
    green.add_geometry(part, node_name=key, geom_name=key)
green.export("GreenWall.glb")
source = tm.load("../flex-wall/Corridor.glb", process=False)
for name, mesh in source.geometry.items():
    if name in ("Bridge", "Observed"):
        v = mesh.triangles_center[:, [0, 2, 1]] * [1000, -1000, 1000]
        uv = cams[0][1](v)
        poly = np.int32(
            [
                [340, 152],
                [400, 123],
                [489, 66],
                [520, 130],
                [537, 181],
                [514, 237],
                [456, 303],
                [401, 321],
                [342, 237],
            ]
        )
        inside = (
            np.array([cv2.pointPolygonTest(poly, tuple(a), False) >= 0 for a in uv])
            & (v[:, 1] > 246)
            & (v[:, 2] > -216)
        )
        for key, mask, col in [
            (name, ~inside, [72, 139, 115]),
            ("Foil" + name, inside, [202, 158, 64]),
        ]:
            add(key, mesh.submesh([np.where(mask)[0]], append=True, repair=False), col)
    else:
        scene.add_geometry(mesh, node_name=name, geom_name=name)
scene.export("PhotoCorridor.glb")
# Keep the hypothesis out of the base export.
for key, part in tm.load("corner/RailCorner.glb",process=False).geometry.items():
    scene.add_geometry(part,node_name=key,geom_name=key)
for key, part in tm.load("revised/RailCorner.glb",process=False).geometry.items():
    scene.add_geometry(part,node_name=key,geom_name=key)
for key, part in tm.load("sheet/RailSheet.glb",process=False).geometry.items():
    scene.add_geometry(part,node_name=key,geom_name=key)
for name, v in [
    (
        "WallScan",
        np.vstack(
            [np.load("../flex-wall/panel.npz")["scan"][:, :3], q[q[:, 1] < 190, :3]]
        ),
    ),
    (
        "HardwareScan",
        np.load(
            Path.home()
            / "Documents/TurboExo-work-2026-12-18/scan-handoff/exhaust16/hardware.npz"
        )["xyz"],
    ),
    ("ShieldScan", pts[::3, :3]),
]:
    scene.add_geometry(tm.points.PointCloud(gl(v)), node_name=name, geom_name=name)
photos = {}
for id, (a, h, R, c) in zip([*obs, 3076, 3077, 3078], [*cams, c76, c77, c78]):
    path = (
        Path.home()
        / f"Documents/TurboExo-work-2026-12-18/photos/received-2026-12-18/IMG_{id}.jpg"
    )
    photos[id] = dict(
        f=a[6],
        pos=gl(c[None])[0].tolist(),
        up=gl(-R[1:2])[0].tolist(),
        forward=gl(R[2:3])[0].tolist(),
        url="data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode(),
    )
Path("Inspect.html").write_text(
    Path("template.html")
    .read_text()
    .replace("DATAHERE", base64.b64encode(scene.export(file_type="glb")).decode())
    .replace("JSHERE", Path("/tmp/photos.js").read_text())
    .replace("CAMERAS", json.dumps(photos))
)
