"""Reference hardware only. Local x runs from ear toward pipe, y toward tube."""
from clamp import *

def parts():
    cross=cq.Plane(tuple(center),tuple(up),(0,1,0))
    band=(cq.Workplane(cross).moveTo(-7,0).lineTo(38.2,0)
          .threePointArc((62.5,24.3),(38.2,48.6))
          .threePointArc((21.017,41.483),(13.9,24.3)).lineTo(13.9,5)
          .threePointArc((13.0213,2.8787),(10.9,2)).lineTo(-7,2).lineTo(-7,1.02).lineTo(10.9,1.02)
          .threePointArc((13.7284,2.1716),(14.9,5)).lineTo(14.9,24.3)
          .threePointArc((21.7244,40.7756),(38.2,47.6))
          .threePointArc((61.5,24.3),(38.2,1)).lineTo(-7,1).close())
    # Closed ears share a face. Fuse that contact as one piece for viewing.
    tube=center+38.2*up-24.3*inward
    def axial(r,a,b):
        return cq.Solid.makeCylinder(r,b-a,tuple(center+a*inward),tuple(inward))
    strap=band.extrude(6,both=True).val().cut(axial(2.8,-1,3))
    liner=(cq.Workplane(cross).center(38.2,24.3).circle(23.3).circle(22.5).extrude(6,both=True).val())
    bolt=axial(2.5,-2,18).fuse(axial(4.25,-7,-2))
    washer=axial(7.5,9,10).cut(axial(2.75,8,11))
    nut=cq.Workplane(plane).workplane(offset=10).polygon(6,9.24).extrude(5).val().cut(axial(2.5,9,16))
    return [('Band',strap,'5de0cd'),('Rubber',liner,'34454d'),('M5',bolt,'f7db86'),('Washer',washer,'d6e2ea'),('Nut',nut,'f7db86')]

if __name__=='__main__':
    from frame import local
    shell=cq.importers.importStep('holder.step').val()
    p=local(np.load('/tmp/crop.npy'))-center
    q=p[abs(p[:,1])<6]
    for name,s,_ in parts():
        print(name,s.isValid(),s.Volume(),shell.intersect(s).Volume())
    from scipy.optimize import least_squares
    x=q@up;z=-q@inward
    k=(x>12)&(x<64)&(z>-3)&(z<31)
    print('fit',least_squares(lambda a:np.hypot(x[k]-a[0],z[k]-a[1])-a[2],[38,24,22],loss='soft_l1',f_scale=.25).x)
    print('ear obstructions',sum((x>-7)&(x<15)&(z>0)&(z<7)))
