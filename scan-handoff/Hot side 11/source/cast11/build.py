import json
from pathlib import Path

import numpy as np
import trimesh as tm
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from skimage.measure import marching_cubes

from coords import G, O

root = Path(__file__).parent
center = np.array([564., -185.])
head_ports = np.array(json.loads((Path.home() / 'Documents/TurboExo scans 2026-12-18/Exhaust study 05/Paths.json').read_text())[:4])[:, 0]
t3_bolts = np.array([[-42.5, 26], [42.5, 26], [-42.5, -26], [42.5, -26]])
wrx_bolts = np.array([[0, 39], [-47, -13], [47, -13]])

def write(mesh, name):
    assert mesh.is_watertight, name
    print(name, len(mesh.faces), mesh.bounds.round(2), 'vol', round(mesh.volume), flush=True)
    mesh.vertices = mesh.vertices @ G.T + O
    if np.linalg.det(G) < 0:
        mesh.invert()
    mesh.export(root / (name + '.ply'))

def rounded_rect(w, h, r):
    return box(-w/2+r, -h/2+r, w/2-r, h/2-r).buffer(r, quad_segs=18)

def plate(poly, y0, y1):
    mesh = tm.creation.extrude_polygon(poly, y1-y0, engine='earcut')
    mesh.vertices = mesh.vertices[:, [0, 2, 1]]
    mesh.vertices += [*center[:1], y0, center[1]]
    mesh.invert()
    return mesh

def ring(poly, n=128):
    points = np.array([poly.exterior.interpolate(s, normalized=True).coords[0] for s in np.arange(n)/n])
    ang = np.arctan2(points[:, 1], points[:, 0])
    args = np.argsort(ang)
    return np.stack([np.interp(np.linspace(-np.pi,np.pi,n,endpoint=False), ang[args], points[args, i], period=2*np.pi) for i in range(2)], axis=1)

def loft_bore():
    n = 128
    start = ring(rounded_rect(58, 45, 10), n)
    theta = np.linspace(-np.pi,np.pi,n,endpoint=False)
    end = 27 * np.c_[np.cos(theta), np.sin(theta)]
    v = np.r_[start, start, end, end]
    vertices = np.c_[v[:,0] + center[0], np.repeat([247,249,263,265],n), v[:,1] + center[1]]
    faces=[]
    for j in range(3):
        for i in range(n):
            k=i+j*n
            m=(i+1)%n+j*n
            faces.extend([[k,m,k+n],[m,m+n,k+n]])
    for i in range(1,n-1):
        faces.extend([[0,i+1,i],[3*n,3*n+i,3*n+i+1]])
    mesh=tm.Trimesh(vertices,faces)
    tm.repair.fix_normals(mesh)
    return mesh

def cylinder(x,y,z,r,h,sections=32):
    mesh=tm.creation.cylinder(radius=r,height=h,sections=sections)
    mesh.apply_transform(tm.transformations.rotation_matrix(np.pi/2, [1, 0, 0]))
    mesh.apply_translation([x,y,z])
    return mesh

def adapter():
    base = rounded_rect(107, 75, 11)
    peak = Polygon([(-25,30),(-11,48),(0,54),(11,48),(25,30)]).buffer(2)
    outline = unary_union([base,peak,*[Point(x,z).buffer(13) for x,z in wrx_bolts[1:]]]).buffer(4).buffer(-4)
    solid = plate(outline,249,263)
    tools=[loft_bore()]
    for x,z in t3_bolts:
        tools.append(cylinder(x+center[0],256,z+center[1],5.25,18))
        tools.append(cylinder(x+center[0],262,z+center[1],7.8,8))
    for x,z in wrx_bolts:
        tools.append(cylinder(x+center[0],256,z+center[1],4.8,18))
    mesh=tm.boolean.difference([solid,*tools],engine='manifold')
    write(mesh,'Inlet')

def smooth_min(a,b,r):
    correction=np.maximum(r-abs(a-b),0)
    return np.minimum(a,b)-correction**2/(4*r)

def sweep(points, radii, hollow=False):
    along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    arclength=np.linspace(0,along[-1],int(along[-1]/2)+1)
    p=PchipInterpolator(along,points,axis=0)(arclength)
    rad=PchipInterpolator(along,radii,axis=0)(arclength)
    dist,i=cKDTree(p).query(grid,workers=4)
    delta=grid-p[i]
    tangent=np.gradient(p,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    axial=np.einsum('ij,ij->i',delta,tangent[i])
    across=np.sqrt(np.maximum(0,dist**2-axial**2))
    r,v=rad[i].T
    dz=delta[:,2]
    distance=(np.sqrt((across**2-dz**2).clip(0)+dz**2*(r/v)**2+axial**2)-r)
    return distance.reshape(shape)

def round_box(x,y,z,cx,cy,cz,hx,hy,hz,r):
    a,b,c=abs(x-cx)-hx+r,abs(y-cy)-hy+r,abs(z-cz)-hz+r
    return np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2+np.maximum(c,0)**2)+np.minimum(np.maximum(np.maximum(a,b),c),0)-r

def manifold():
    global grid,shape
    step = 1.35
    origin=np.array([379,134,-255.])
    axes=[np.arange(a,b,step,dtype=np.float32) for a,b in zip(origin,[756,254,-109])]
    shape=tuple(map(len,axes))
    X,Y,Z=np.meshgrid(*axes,indexing='ij',sparse=True)
    grid=np.stack(np.broadcast_arrays(X,Y,Z),axis=-1).reshape(-1,3)
    outer=np.full(shape,100.,dtype=np.float32)
    inner=outer.copy()
    port_paths=[]
    studs=[(408,-166),(503,-174),(633,-182),(729,-191)]
    for n,(x,_,z) in enumerate(head_ports):
        heading=1 if n<2 else -1
        bend_x=[463,511,620,668][n]
        max_y=[207,202,202,205][n]
        entry=np.array([[x,149,z],[x,174,z],[bend_x,max_y,z-1], [564-heading*43,207,z-1],[564-heading*17,214,-193],[564,224,-188]])
        if n in (1,2):
            entry=np.delete(entry, 3,axis=0)
        radii=np.tile([22.,19.],(len(entry),1))
        radii[0]=[25,22]
        radii[-1]=[21,20]
        outer=smooth_min(outer,sweep(entry,radii),7)
        inner_path=np.r_[[[x,132,z]],entry[1:]]
        inner=smooth_min(inner,sweep(inner_path,radii-[6,5]),5)
        # Each head port has a local land around its gasket opening.
        land=round_box(X,Y,Z,x,150,z,36,9,28,8)
        outer=smooth_min(outer,land,4)
        port_paths.append(entry)
    # The paired runners meet below the T3 mounting face.
    exit_path=np.array([[564,213,-191],[564,225,-182],[564,241,-183],[564,249,-185]])
    outer=smooth_min(outer,sweep(exit_path,np.array([[29,41],[32,45],[30,34],[31,30]])),8)
    inner=smooth_min(inner,sweep(np.r_[exit_path,[[564,261,-185]]],np.array([[20,19],[24,23],[25,22],[26,22],[26,22]])),6)
    bridge=round_box(X,Y,Z,566,151,-211-.07*(X-566),171,8,18,7)
    outer=smooth_min(outer,bridge,3)
    t3_land=round_box(X,Y,Z,564,239,-185,53.5,10,36.5,8)
    outer=smooth_min(outer,t3_land,4)
    t3_open=round_box(X,Y,Z,564,245,-185,29,19,22.5,9)
    inner=smooth_min(inner,t3_open,5)
    for x,z in studs:
        boss=np.maximum(np.hypot(X-x,Z-z)-13,abs(Y-151)-10)
        outer=smooth_min(outer,boss,4)
        hole=np.maximum(np.hypot(X-x,Z-z)-4.25,abs(Y-152)-18)
        inner=np.minimum(inner,hole)
    for dx,dz in t3_bolts:
        hole=np.maximum(np.hypot(X-center[0]-dx,Z-center[1]-dz)-4.7,abs(Y-244)-13)
        inner=np.minimum(inner,hole)
    for x, y, z, top in [(467,187,-192,-134),(670,191,-208,-147)]:
        boss_path=np.array([[x,y+7,z],[x+1,y+2,z+21],[x+4,y,top-4]])
        boss=sweep(boss_path,np.array([[11.,11.],[8.8,8.8],[8.2,8.2]]))
        outer=smooth_min(outer,np.maximum(boss,Z-top),3)
        blind=np.maximum(np.hypot(X-x-4,Y-y)-3.5,top-12-Z)
        inner=np.minimum(inner,blind)
    field=np.maximum(np.maximum(outer,-inner),np.maximum(Y-249,142-Y))
    field=gaussian_filter(field,.58)
    v,f,_,_=marching_cubes(field,level=0,spacing=[step]*3,allow_degenerate=False)
    mesh=tm.Trimesh(v+origin,f)
    tm.repair.fix_normals(mesh,multibody=True)
    mesh=max(mesh.split(only_watertight=True),key=lambda m:m.volume)
    write(mesh,'Manifold')

if __name__=='__main__':
    adapter()
    manifold()
