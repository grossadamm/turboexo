"""Generate a first-order Gmsh volume mesh from a holder STEP."""
import argparse
import gmsh
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("step")
parser.add_argument("output")
parser.add_argument("--size", type=float, default=6.0)
args = parser.parse_args()
gmsh.initialize()
try:
    gmsh.option.setNumber("General.NumThreads", 4)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.2)
    gmsh.option.setNumber("Mesh.MeshSizeMax", args.size)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.model.occ.importShapes(args.step)
    gmsh.model.occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1
    # Smaller elements at the two washers and display screws.
    sites = np.array([[167,-6.3,-116],[167,190.3,-116],[91,5.5,-8.4],
                      [136,4.8,-95.7],[90,179.2,-10.4],[135,178.5,-97.7]])
    def size_at(dim, tag, x, y, z, size):
        dist = np.min(np.sum((sites - [x,y,z])**2, axis=1)) ** .5
        refined = args.size * (.28 + .72 * min(1.0, max(0., (dist-5)/12)))
        return min(size, refined)
    gmsh.model.mesh.setSizeCallback(size_at)
    gmsh.model.mesh.generate(3)
    tags, coords, _ = gmsh.model.mesh.getNodes()
    _, elements = gmsh.model.mesh.getElementsByType(4)
    sort = np.argsort(tags)
    tets = sort[np.searchsorted(tags[sort], elements)].reshape(-1,4)
    print(f"{len(coords)//3} nodes, {len(tets)} tetrahedra")
    np.savez_compressed(args.output, p=coords.reshape(-1,3), t=tets)
finally:
    gmsh.finalize()
