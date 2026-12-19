"""Full-width, flat removable face in the original display coordinate frame."""
import cadquery as cq
import numpy as np
from OCP.gp import gp_Trsf, gp_Ax3, gp_Pnt, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

u,_,vt=np.linalg.svd([[0.006708, -0.461266, -0.887237], [-0.999912, 0.007029, -0.011214], [0.011409, 0.887234, -0.461178]])
axes=u@vt
pose=gp_Trsf()
pose.SetTransformation(gp_Ax3(gp_Pnt(110.3087,91.985,-54.5123),gp_Dir(*axes[:,2]),gp_Dir(*axes[:,0])),gp_Ax3())
def model(s):
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped,pose,True).Shape())
def box(x,y,w,h):
    return cq.Solid.makeBox(2*x,2*y,h-w,(-x,-y,w))

def cover():
    # Keep the stepped aperture, locating lips and screw seats from the approved trim.
    original=cq.importers.importStep('trim-core.step').val()
    window=box(80,52,-5,4)
    core=original.intersect(model(window.fuse(box(91,56,-5,.65))))
    blank=model(box(122,66,.6,2.3).cut(box(79,51,-5,4)))
    blank=blank.intersect(cq.Solid.makeBox(110,233,105,(50,-24.5,-108.5)))
    plate=blank.fuse(core).clean()
    for x in [-86.85,86.85]:
        for y in [-49.2,49.2]:
            hole=cq.Solid.makeCylinder(1.8,8,(x,y,-4))
            chamfer=cq.Solid.makeCone(1.8,2.15,.35,(x,y,2.05))
            plate=plate.cut(model(hole.fuse(chamfer)))
    return plate.clean()

def pocket(shell):
    seat=model(box(130,72,.10,15)).intersect(cq.Solid.makeBox(120,234,110,(40,-25,-113)))
    return shell.cut(seat).clean()
