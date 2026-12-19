import numpy as np
from fit import unit
tabs=np.loadtxt('tabs.txt',delimiter=',')
points,normals=tabs[:,:3],tabs[:,3:]
y=unit(points[1]-points[0])
z=unit(np.cross(-normals.mean(0),y))
R=np.column_stack((np.cross(y,z),y,z))
anchor=np.array([168.,92.,-116.])
def local(p):
    return (p-points.mean(0))@R+anchor
if __name__=='__main__':
    print(local(points),normals@R)
