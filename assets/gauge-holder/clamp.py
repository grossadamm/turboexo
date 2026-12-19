"""Single tube-clamp interface on the bed-facing end, dimensions in mm."""
import cadquery as cq
import numpy as np

width = 5.6
travel = 10.
thickness = 9.
up = np.array([1.,0.,1.])/np.sqrt(2)
inward = np.array([-1.,0.,1.])/np.sqrt(2)
center = np.array([278.5,200.,-60.]) + 46.5*up
plane = cq.Plane(tuple(center),tuple(up),tuple(inward))

def add_mount(shell):
    # Keep the tube side planar and carry the load into a broad inner pad.
    pad=(cq.Workplane(plane).workplane(offset=1).rect(30,20).extrude(thickness-1)
         .edges(cq.selectors.ParallelDirSelector(plane.zDir)).fillet(3)
         .faces(cq.selectors.DirectionMinMaxSelector(plane.zDir,True)).edges().fillet(1.5).val())
    slot=cq.Workplane(plane).slot2D(width+travel,width).extrude(thickness+1,both=True).val()
    result=shell.fuse(pad).cut(slot).clean()
    # Check inner tool access and the complete slot travel.
    for offset in [-travel/2,0,travel/2]:
        base=center+offset*up
        tool=cq.Solid.makeCylinder(7.8,8,tuple(base+(thickness+.01)*inward),tuple(inward))
        bolt=cq.Solid.makeCylinder(width/2-.1,thickness+2,tuple(base-inward),tuple(inward))
        assert result.intersect(tool).Volume()<.001
        assert result.intersect(bolt).Volume()<.001
    return result
