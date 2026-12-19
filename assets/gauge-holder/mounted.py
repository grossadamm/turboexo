"""Pack the Master 16 VehicleScan and installed CAD into a portable viewer."""
from pathlib import Path
import base64, json, sys
import cadquery as cq
import trimesh as tm
import numpy as np
from frame import R, points, anchor, normals

def vehicle_to_gl(v):
    return v[:,[0,2,1]]*[1,1,-1]

def installed(v):
    return vehicle_to_gl((v-anchor)@R.T+points.mean(0))

def pack(a):
    return base64.b64encode(a.tobytes()).decode()

def add(name,m,color):
    # GLB stays in Master axes (m). Viewer rotates to face the display from -X.
    m.visual.face_colors=[*bytes.fromhex(color),255]
    scene.add_geometry(m,node_name=name,geom_name=name)
    v=m.vertices[:,[2,1,0]]*[1000,1000,-1000]
    payload.append([name,color,pack(v.astype('<f4')),pack(m.faces.astype('<u4'))])

if __name__=='__main__':
    src=tm.load(Path(sys.argv[1]),process=False)
    raw=src.geometry['VehicleScan']
    assert len(raw.faces)==4441838 and np.allclose(src.graph['VehicleScan'][0],np.eye(4))
    scene=tm.Scene()
    payload=[]
    v=raw.vertices
    inside=((v>[-.53,-.32,-.758])&(v<[.32,.25,.07])).all(1)
    near=((v>[-.245,-.056,-.50])&(v<[-.19,.003,-.236])).all(1)
    selected=inside[raw.faces].any(1)
    detail=near[raw.faces].any(1)
    for name,mask,count,color in [('Cockpit',selected&~detail,155000,'607888'),
                                  ('Steel tabs',detail,None,'acc6c9')]:
        m=tm.Trimesh(v,raw.faces[mask],process=False)
        m.remove_unreferenced_vertices()
        if count and len(m.faces)>count:
            m=m.simplify_quadric_decimation(face_count=count)
        add(name,m,color)
    # CAD assembly in hood mm, including real screen lug geometry and fasteners.
    solids=cq.importers.importStep('assembly.step').val().Solids()
    print('solids',len(solids),[round(s.Volume()) for s in solids])
    for i,s in enumerate(solids):
        vs,fs=s.tessellate(.04,.14)
        m=tm.Trimesh(installed(np.array([p.toTuple() for p in vs]))*.001,fs,process=False)
        name,color=[('Closed holder','f6aa52'),('Frame','a6b5c0'),('Glass','17232d'),
                    ('Screen','157699'),('Fascia','32465b')][i] if i<5 else (f'Hardware {i}','b4bfc5')
        add(name,m,color)
    for i,(p,n) in enumerate(zip(points,normals)):
        m=tm.creation.annulus(r_min=3,r_max=6,height=1,sections=48)
        m.apply_transform(tm.geometry.align_vectors([0,0,1],n))
        m.vertices=vehicle_to_gl(m.vertices+p+n*.5)*.001
        add(['Passenger spacer','Driver spacer'][i],m,'6ce7cb')
    print([(k,len(m.faces)) for k,m in scene.geometry.items()][:8])
    from pclamp import parts
    for label,shape,tint in parts():
        vs,fs=shape.tessellate(.03,.1)
        add("Clamp "+label,tm.Trimesh(installed(np.array([p.toTuple() for p in vs]))*.001,fs,process=False),tint)
    scene.export('mounted.glb')
    contacts=np.load('support-contact.npz')
    tips=installed(contacts['p']+.12*contacts['n'])[:,[2,1,0]]*[1,1,-1]
    payload.append(['Support tips','ff245c',pack(tips.astype('<f4')), ''])
    Path('inspect.html').write_text(Path('viewer.html.in').read_text().replace('PAYLOAD',json.dumps(payload,separators=(',',':'))))
