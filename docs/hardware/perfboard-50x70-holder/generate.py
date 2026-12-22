"""Generate mm-scale STL. Requires trimesh, manifold3d, numpy."""
from pathlib import Path
import json, math
import trimesh as t
OUT=Path(__file__).resolve().parent

def box(size, at):
    m=t.creation.box(extents=size); m.apply_translation(at); return m

def cyl(r,h,at,sections=64):
    m=t.creation.cylinder(radius=r,height=h,sections=sections);m.apply_translation(at);return m

# Board 50 x 70 x 1.6; corner centres 46.4 x 66 (Adafruit 4786).
# Flat base 60 x 80, R3 corners; four external mounting ears.
base=[box((54,80,3),(0,0,1.5)),box((60,74,3),(0,0,1.5))]
for x in (-27,27):
    for y in (-37,37):base.append(cyl(3,3,(x,y,1.5)))
for x in (-20,20):
    for y in (-43,43):base.append(cyl(5,3,(x,y,1.5)))
for x in (-23.2,23.2):
    for y in (-33,33):base.append(cyl(3,10,(x,y,7.5))) # z2.5..12.5
solid=t.boolean.union(base,engine='manifold')
cuts=[]
for x in (-23.2,23.2):
    for y in (-33,33):
        cuts.append(cyl(1.3,16,(x,y,7))) # M2 clearance, 2.6 mm
        cuts.append(cyl(4.4/math.sqrt(3),2.0,(x,y,0.8),6)) # underside M2 nut pocket to z1.8
for x in (-20,20):
    for y in (-43,43):cuts.append(cyl(1.7,5,(x,y,1.5))) # M3 mounting
mesh=t.boolean.difference([solid,*cuts],engine='manifold')
mesh.export(OUT/'perfboard-50x70-holder.stl')
assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0
assert len(mesh.split())==1
check=dict(units='mm',watertight=bool(mesh.is_watertight),connected_solids=len(mesh.split()),bounds_mm=mesh.bounds.tolist(),volume_mm3=float(mesh.volume),triangles=len(mesh.faces),board_mm=[50,70,1.6],board_mount_spacing_mm=[46.4,66],board_underside_z_mm=12.5,clearance_above_base_mm=9.5,board_screw_clearance_diameter_mm=2.6,nut_pocket_across_flats_mm=4.4,external_mount_spacing_mm=[40,86])
(OUT/'validation.json').write_text(json.dumps(check,indent=2)+'\n')
print(json.dumps(check,indent=2))
