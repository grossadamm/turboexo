from coords import *
import trimesh as tm,json,gzip,base64
out=file.parent/'Hot side 11';out.mkdir(exist_ok=True)
r=Path('assembly11');scene=tm.Scene();parts=[]
colors=json.loads(Path('corridor10/colors.json').read_text())
colors.update(Manifold='b0714c',Inlet='b0c9d3',Turbine='827e7b',Compressor='96acbb',Core='4e656e',Adapter='80b9c6',Clamp='c6d2d3',Bend='39b8ba',Flex='dc9753',Braid='c49563',Collar='e7b975',Firewall='dcaa5c',ReturnFill='9b845a')
def add(n,m):
 print(n,len(m.faces))
 assert (n=='Scan' or m.area_faces.min()>0) and np.isfinite(m.vertices).all()
 if n!='Scan':parts.append(m.copy())
 m.vertices=((m.vertices-O)@G)[:,[0,2,1]]*[.001,.001,-.001]
 m.visual.face_colors=tm.visual.color.hex_to_rgba('#'+colors[n]);scene.add_geometry(m,node_name=n,geom_name=n)
old=tm.load(file.parent/'Exhaust corridor 10/Assembly.glb',process=False)
for n,m in old.geometry.items():
 if n=='Outlet':continue
 m.vertices=(m.vertices[:,[0,2,1]]*[1000,-1000,1000])@G.T+O;add(n,m)
for folder,ns in [('assembly11',['Turbine','Core','Compressor']),('cast11',['Manifold','Inlet']),('flange11',['Adapter','Clamp'])]:
 for n in ns:
  path=Path(folder)/(n+'.ply')
  if path.exists():add(n,tm.load(path,process=False))
tm.util.concatenate(parts).export(out/'Assembly.ply')
scene.export(str(out/'Assembly.glb'),include_normals=False)
p=(v-O)@G;k=((p>[-410,108,-590])&(p<[764,672,-86])).all(1)
m=tm.Trimesh(v,t[k[t].all(1)],process=False);m.remove_unreferenced_vertices();add('Scan',m)
(r/'colors.json').write_text(json.dumps(colors))
(r/'data').write_text(base64.b64encode(gzip.compress(scene.export(file_type='glb',include_normals=False),1)).decode())
