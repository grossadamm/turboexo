"""Compare holder stiffness under distributed quasi-static loads (mm, N, MPa)."""
import argparse
import json

import numpy as np
from pypardiso import spsolve
from scipy.sparse import coo_matrix
from skfem import Basis, ElementTetP1, ElementTetP2, ElementVector, FacetBasis, LinearForm, MeshTet, asm
from skfem.models.elasticity import linear_elasticity, lame_parameters

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("mesh")
parser.add_argument("--order", type=int, choices=[1,2], default=2)
parser.add_argument("--young", type=float, default=1800.)
args = parser.parse_args()
data = np.load(args.mesh)
mesh = MeshTet(data["p"].T, data["t"].T)
element = ElementVector(ElementTetP1() if args.order == 1 else ElementTetP2())
basis = Basis(mesh, element)
# A globally conforming displacement interpolation. Curved surfaces remain faceted.
face = FacetBasis(mesh, element, intorder=5)
location = face.global_coordinates()
normals = face.normals
print(f"{basis.N} DOFs", flush=True)

def radial_distance(center, axis, points):
    rel = points - np.asarray(center)[(slice(None),) + (None,) * (points.ndim-1)]
    depth = np.einsum('i,i...->...', axis, rel)
    radius_squared = np.maximum(0, np.sum(rel**2, axis=0) - depth**2)
    return depth, np.sqrt(radius_squared)

pad_centers = [[168.,-6.29818617,-116.],[168.,190.29818617,-116.]]
pad_normals = [[-.999770788,-.000123052406,-.0214094660],
               [-.999763818,-.00373413733,.0214094660]]
fixed_dofs = []
for center, normal in zip(pad_centers, pad_normals):
    depth, radius = radial_distance(center, normal, basis.doflocs)
    fixed = np.flatnonzero((abs(depth-1)<1e-5) & (radius<7.0))
    assert len(fixed)>30
    fixed_dofs.append(fixed)
    print(f"Fixed footprint: {len(fixed)//3} nodes", flush=True)
fixed = np.concatenate(fixed_dofs)
free = np.setdiff1d(np.arange(basis.N), fixed)

@LinearForm
def surface_force(v, w):
    return np.einsum("i...,i...->...", v, w.force)

def distribution(weights, direction):
    integral = np.sum(weights * face.dx)
    assert integral > 5, integral
    weights = weights / integral
    print(f"Unnormalized contact integral {integral:.2f} mm²", flush=True)
    return asm(surface_force, face, force=np.asarray(direction)[:,None,None]*weights)

def patch(diameter_coordinate):
    return np.maximum(0., 1-diameter_coordinate**2)**2

# Treat the two pressure patches independently as hand loads. Both are on
# baseline/revision surfaces beyond the screen; the corner is before the relief.
driver_lip = distribution(
    patch((location[0]-5)/4) * patch((location[1]-92)/22)
    * (normals[2]>.95) * (abs(location[2])<.001),
    [0,0,-1])
roof_edge = distribution(
    patch((location[0]-319)/4) * patch((location[1]-92)/22)
    * (normals[2]>.4) * (abs(location[2]+.42*(location[0]-303))<.001),
    [0,0,-1])
roof_corner = distribution(
    patch((location[0]-295)/7) * patch((location[1]+13)/10)
    * (normals[2]>.95) * (abs(location[2])<.001),
    [0,0,-1])

# Centers and normals of the CAD front screw seats as projected onto the bores.
screen_axis = np.array([-.887236677016,-.011214076229,-.461178190564])
hole_axes = [
    [99.819808206418,5.635335635076,-3.828070569067],
    [145.20835702009,4.943686621268,-91.13191503327],
    [98.654643917724,179.32012217593,-5.809816373956],
    [144.0431927314,178.62847316213,-93.11366083816],
]
screen_seat_plane_points = [
    [91.94772996524961,4.98954589310765,-7.966083952501444],
    [137.30694369092842,4.58391499660463,-95.22044702855693],
    [90.77321642987067,179.7767700757326,-9.956650263809557],
    [136.1633061152812,178.28238188183226,-97.24393960758177],
]
screen_parts = []
for hole, plane in zip(hole_axes, screen_seat_plane_points):
    center = np.asarray(hole) + np.dot(screen_axis, np.subtract(plane,hole))*screen_axis
    depth, radius = radial_distance(center, screen_axis, location)
    screen_parts.append(patch(radius/5.) * (abs(depth)<1e-5)
                        * (np.einsum("i,i...->...", screen_axis, normals)>.99))
screen_down = sum(distribution(weights,[0,0,-1]) for weights in screen_parts)*.25
screen_push = sum(distribution(weights,-screen_axis) for weights in screen_parts)*.25
cases = {"driver_facing_lip": driver_lip, "roof_forward_edge": roof_edge,
         "roof_passenger_corner": roof_corner,
         "display_down": screen_down, "display_push": screen_push}
load = np.column_stack(list(cases.values())) * 10.

print("Assembling stiffness", flush=True)
lam, mu = lame_parameters(args.young, 0.35)
if args.order == 1:
    # Exact element matrix for linear tetrahedra.
    nodes = mesh.p.T[mesh.t.T]
    jac = (nodes[:, 1:] - nodes[:, :1]).transpose(0, 2, 1)
    volume = np.abs(np.linalg.det(jac)) / 6.
    g = np.empty((len(nodes), 4, 3))
    g[:, 1:] = np.linalg.inv(jac)
    g[:, 0] = -g[:, 1:].sum(axis=1)
    gradient_product = np.einsum("eai,ebj->eaibj", g, g)
    gradient_dot = np.einsum("eai,ebi->eab", g, g)
    k = lam*gradient_product + mu*gradient_product.transpose(0, 1, 4, 3, 2)
    k += mu*gradient_dot[:, :, None, :, None]*np.eye(3)[None, None, :, None, :]
    k *= volume[:, None, None, None, None]
    edofs = basis.element_dofs.T
    rows = np.repeat(edofs, 12, axis=1).ravel()
    cols = np.tile(edofs, (1, 12)).ravel()
    stiffness = coo_matrix((k.ravel(), (rows, cols)), shape=(basis.N, basis.N)).tocsr()
else:
    stiffness = asm(linear_elasticity(lam, mu), basis)
print(f"Solving {len(free)} DOFs, {stiffness.nnz} matrix entries", flush=True)
u = np.zeros_like(load)
u[free] = spsolve(stiffness[free][:,free].tocsr(), load[free])
residual = stiffness @ u - load
responses = {}
for i, name in enumerate(cases):
    displacement = u[:,i].reshape(-1,3)
    resultant = load[:,i].reshape(-1,3).sum(axis=0)
    reaction = residual[fixed,i]
    reaction_sum = np.bincount(fixed%3, weights=reaction, minlength=3)
    responses[name] = {
        "weighted_load_patch_displacement_mm": float(load[:,i] @ u[:,i]/10.),
        "max_mesh_displacement_mm": float(np.linalg.norm(displacement,axis=1).max()),
        "relative_equilibrium_error": float(np.linalg.norm(residual[free,i])
                                            / np.linalg.norm(load[free,i])),
        "reaction_plus_force_N": (reaction_sum+resultant).tolist(),
    }
print(json.dumps(responses, indent=2))
