"""Build in hood coordinates, mm. Run from this directory."""
import cadquery as cq
import trimesh
from clamp import add_mount
import fullface
from frame import R, points, normals, local, unit, np

def read(name):
    return cq.importers.importStep(name+'.step').val()

def foot(origin,n,side):
    # Broad plate across the cheek cavity. Its outer edge is buried in the skin.
    vertical=unit(np.cross([0,1,0],n))
    u=unit(np.cross(n,vertical))*side
    plane=cq.Plane(tuple(origin+n),tuple(u),tuple(n))
    sign=np.sign(plane.yDir.z)
    outline=[(-20,-10),(7,-10),(11,-6),(11,21),(5,41),(-20,41)]
    body=(cq.Workplane(plane).polyline([(x,h*sign) for x,h in outline])
          .close().extrude(8.5).edges(cq.selectors.ParallelDirSelector(plane.zDir))
          .fillet(3).val())
    slot=cq.Workplane(plane).slot2D(9,6).extrude(12,both=True).val()
    return body.cut(slot)

def plate(y,depth,profile,r=0):
    wp=cq.Workplane('XZ',origin=(0,y,0)).polyline(profile).close().extrude(depth)
    solid=wp.val()
    if r:
        lower=[e for e in wp.edges('|Y').vals() if e.Center().z < -5]
        solid=solid.fillet(r,lower)
    return solid

def face_x(drop):
    """Front surface of each return, measured down from the roof."""
    return 79 + (drop - 2) * 50 / 96

def cheek(s):
    # Full-depth outboard skin with a rolled lower outline and solid roof return.
    y=-28 if s==1 else 212
    # The two short front chamfers keep the part inside the P1S envelope.
    side=plate(y,-3*s,[(0,0),(303,0),(328,-10.5),(218.5,-120),
                       (173,-125),(153,-125),(96,-83),
                       (58,-65),(0,-7)])
    rounds=[e for e in side.Edges() if e.BoundingBox().ylen>2.9 and
            e.Center().z < -30 and e.Center().x<210]
    side=side.fillet(12,rounds)
    roof=cq.Solid.makeBox(303,25,3,(0,-28 if s==1 else 187,-3))
    # A continuous face beside the glass hides the pocket between the two walls.
    jamb=plate(y+2*s,-25*s,[(79,-2),(87.5,-2),(face_x(106)+8.5,-106),(face_x(106),-106)])
    skin=side.fuse(roof,jamb).clean()
    top=[e for e in skin.Edges() if abs(e.Center().y-y)<.001
         and abs(e.Center().z)<.001 and e.Length()>270]
    skin=skin.fillet(2.4,top)
    if s==1:
        # Internal relief for the upper passenger nut as it slides into its seat.
        skin=skin.cut(cq.Solid.makeBox(14,18,2,(89,-21,-4.1))).clean()
    return skin

if __name__=='__main__':
    shell=read('shade')
    # Fill only the triangular windows, matching the 3 mm cheek thickness.
    # Smaller wires on these same faces are side-loading nut channels.
    for y,depth in [(-4.24,3),(188.25,-3)]:
        window, = [w for face in shell.Faces()
                   if face.BoundingBox().ylen < 1e-5 and abs(face.Center().y-y)<1e-5
                   for w in face.innerWires() if 190 < w.Length() < 210]
        panel=cq.Solid.extrudeLinear(window,[],(0,depth,0))
        print('Closed panel mm3', panel.Volume())
        total=shell.Volume()+panel.Volume()
        shell=shell.fuse(panel).clean()
        assert abs(shell.Volume()-total)<.01
    # Pare the original inner cheeks back to the plane of the new returns.
    # Keep the uninterrupted roof underside and all four screen seats.
    for y in (-1,191):
        recess=plate(y,6,[(-1,-3),(face_x(3),-3),(face_x(111),-111),(-1,-111)])
        shell=shell.cut(recess).clean()
    fascia=fullface.cover()
    for o,n,s in zip(local(points),normals@R,[1,-1]):
        pad=foot(o,n,s)
        skin=cheek(s)
        print('skin/foot',skin.intersect(pad).Volume())
        shell=shell.fuse(skin,pad).clean()
        print('solid count',len(shell.Solids()))
    # Full-width end return. The outer diagonal doubles as the print base.
    # The short flat at the passenger end clears the scanned clamp.
    cap=plate(209.5,235,[(278,0),(303,0),(328,-10.5),(278.5,-60),
                         (276.25,-57.75),(322.4,-11.6),(302.4,-3),(278,-3)])
    shell=shell.fuse(cap).clean()
    stop=plate(26,53,[(310,-4.5),(313,-4.5),(313,-25.5),(310,-28.5)])
    transition=plate(27,3,[(309,-4),(325,-10.5),(309,-28)])
    relief=cq.Solid.makeBox(24,60,50,(313,-36,-45))
    shell=shell.fuse(stop,transition).cut(relief).clean()
    # Return behind the bottom bezel connects both pads and screens the gap.
    apron=plate(183,182,[(144,-107),(149,-107),(162,-115),(162,-120),(159,-120),(158,-117)])
    # Corner shelves land on the mount faces above the bolt tool path.
    shelves=[plate(y,25,[(face_x(105.5),-105.5),(161,-105.5),(161,-108),(face_x(108),-108)])
             for y in (-1,210)]
    sill=plate(186,188,[(136.5,-106.8),(149,-106.8),(149,-109.3),(138,-109.3)])
    shell=shell.fuse(apron,sill,*shelves).clean()
    # Carry the two otherwise isolated first layers on the driver rail back
    # to the sill and the mount, behind the screen and its nut route.
    heel=cq.Solid.makeBox(4.2,12.6,10.4,(144.8,175.5,-107.7))
    rib=cq.Solid.makeBox(15.9,2.9,4,(145.6,185.3,-86.5))
    shell=shell.fuse(heel,rib).clean()
    # A tapered lip along the driver edge resists bowing without a vertical fin.
    lip=plate(209.5,235,[(0,-2),(24,-2),(24,-3),(6,-6.6),(0,-6.6)])
    # Hidden transverse roof rib with a printable ramp on the forward side.
    bridge=plate(209.5,235,[(184,-2),(240,-2),(240,-3),(189,-15),(184,-15)])
    shell=shell.fuse(lip,bridge).clean()
    for s in (1,-1):
        # Box in the mount-to-cheek joint above the tab and below the nut seats.
        y=-25.6 if s==1 else 209.6
        haunch=plate(y,-6*s,[(142,-104),(142,-93),(156,-63),(162,-63),
                             (183,-98),(183,-103),(163,-109),(152,-109)])
        # Continue the mounting plate into the inner rail.
        web=plate(-1.7 if s==1 else 188,-2.6*s,
                  [(148,-88),(148,-81),(156,-53),(162,-52),(165,-78),(161,-91)])
        shell=shell.fuse(haunch,web).clean()
    shell=fullface.pocket(add_mount(shell))
    # The clear aperture ahead of the returns must stay free of the old fins.
    for y in (-1,191):
        opening=plate(y,6,[(0,-3.01),(face_x(3.01)-.01,-3.01),
                           (face_x(100)-.01,-100),(0,-100)])
        assert shell.intersect(opening).cut(lip).Volume()<.001
    assert shell.intersect(fascia).Volume()<.001
    for name,part in [('holder',shell),('fascia',fascia)]:
        assert part.isValid() and len(part.Solids())==1
        if name=='fascia':
            part.exportStep('fascia.step')
        else:
            part.exportStep('holder.step')
        part.exportStl(name+'.stl',.015,.09,relative=False)
        m=trimesh.load(name+'.stl')
        print(name,m.is_volume,m.body_count,m.volume,m.bounds)
        assert m.is_volume and m.body_count==1
