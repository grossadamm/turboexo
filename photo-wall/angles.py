from size import *
from pathlib import Path
import base64,json
t,_=trial(16)
def world(ys):return corners(t,16,np.asarray(ys))
cams=[(3078,c78),(3076,c76),(3077,c77),(3081,__import__('rib').cams[0])]
faces=world([-165,46,161])
center=faces.mean(0)
targets=[[56.39,88.63],[25.28,225.91],[21.78,251.97],[247.73,292.01]]
q=np.load('/tmp/railother.npy')
v=q[:,:3]
axis=np.array([t[2],1,t[3]])
axis/=np.linalg.norm(axis)
near=np.linalg.norm(np.cross(v-center[1],axis),axis=1)
print('within25',((near<25)&(v[:,1]<30)&(v[:,1]>-150)).sum())
print('upright region',(((v>[210,-190,-275])&(v<[280,-50,-95])).all(1)).sum())
print('center angle',np.degrees(np.arctan2(*np.diff(c78[1](center[:2]),axis=0)[0,::-1])))
print('long',c78[1](center))
for s in choices[1:9]:
 param=trial(s)[0];line=c78[1](corners(param,s,np.array([-150,46])).mean(0))
 print(s,np.degrees(np.arctan2(*np.diff(line,axis=0)[0,::-1])))
photos=[]
for id,cam in cams:
 path=Path.home()/f'Documents/TurboExo-work-2026-12-18/photos/received-2026-12-18/IMG_{id}.jpg'
 img=base64.b64encode(path.read_bytes()).decode()
 lines=[cam[1](line).round(2).tolist() for line in [*faces,center]]
 photos.append(dict(id=id,img=img,lines=lines))
out=Path('RailAngles.html')
out.write_text(Path('angles.template').read_text().replace('PHOTOS',json.dumps(photos)))
