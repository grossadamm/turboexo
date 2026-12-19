import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const root=document.getElementById('viewer'),renderer=new T.WebGLRenderer({antialias:true,alpha:true}),scene=new T.Scene(),cam=new T.PerspectiveCamera(32,1,.002,10),controls=new OrbitControls(cam,renderer.domElement);
root.prepend(renderer.domElement);renderer.setPixelRatio(Math.min(2,devicePixelRatio));controls.zoomToCursor=true;
scene.add(new T.HemisphereLight(0xf3f8ff,0x8da6be,1.35));
for(let [x,y,z,k] of [[2,5,-3,2],[-2,1,4,1.4],[1,-3,1,.55]]){const light=new T.DirectionalLight(0xffffff,k);light.position.set(x,y,z);scene.add(light)}
import {toCreasedNormals} from 'three/addons/utils/BufferGeometryUtils.js';
const $=s=>root.querySelector(s), colors=EXO_PALETTE11,paths=EXO_PATHS11,meshes=[],modes=[...root.querySelectorAll('#modes button')],views=[...root.querySelectorAll('#views button')],part=$('#part'),spread=$('#spread'),note=$('p')
let mode=0,pose=0,est=true,flow=false,body=true;
const vec=([x,y,z])=>new T.Vector3(x,z,-y).multiplyScalar(.001)
const poses=[[[187,329,-321],[.46,.95,-1],1.39],[[518,273,-248],[-.59,.74,-1],.75],[[564,216,-195],[.18,.65,1],.54],[[476,321,-196],[-.77,.64,-.62],.42],[[302,295,-288],[.52,.2,1],.57],[[10,370,-388],[-1,.62,-.48],.86]]
const info={Manifold:'BuyAParts cast manifold · Four head ports and collector reconstructed from partial coverage.',Inlet:'Custom Fab Shop · T3 to Subaru three-bolt inlet. Plate thickness and hidden opening estimated.',Turbine:'TD04L-13T · Housing axis from the scan. Hidden contours and compressor envelope estimated.',Adapter:'TD04 to 2.5″ V-band · Five-bolt pattern registered to three visible features. Lower pair inferred.',Clamp:'V-band · Simplified clamp envelope around the scanned joint.',Bend:'Elbow · Visible arc fits 64.2 mm OD and 74 mm centerline radius.',Flex:'Braided flex · Approximate 190 mm envelope including the collar. End position unverified.',Body:'Driver footwell · Blue sheets, gold firewall region. Seams and sheet thickness unresolved.'}
const group=n=>['Supported','Inferred','heel','pedals','Firewall','ReturnFill','ReturnFit'].includes(n)?'Body':['Core','Compressor'].includes(n)?'Turbine':['Braid','Collar'].includes(n)?'Flex':n
const moves={Manifold:[0,-160,0],Inlet:[0,-78,0],Adapter:[-95,0,20],Clamp:[-145,0,30],Bend:[-200,0,41],Flex:[-220,-22,-34],Body:[-340,0,0]}
const arrows=new T.Group();scene.add(arrows);
paths.forEach((path,i)=>{
 const c=new T.CatmullRomCurve3(path.map(vec)),mat=new T.MeshBasicMaterial({color:i<5?0xffcf67:0x91fff2,depthTest:false,depthWrite:false,transparent:true});
 const line=new T.Mesh(new T.TubeGeometry(c,70,.00155,8),mat);line.renderOrder=9;arrows.add(line)
 for(let s of (i===7?[.27,.74]:[i<4?.31:.56])){
 let arrow=new T.Mesh(new T.ConeGeometry(.006,.016,24),mat);arrow.position.copy(c.getPointAt(s));arrow.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),c.getTangentAt(s));arrow.renderOrder=10;arrows.add(arrow)}
})
const light=new T.DirectionalLight(0xfff1df,1.4);light.position.set(.65,1.3,-.26);scene.add(light)
const paint=()=>renderer.render(scene,cam)
function size(){cam.aspect=root.clientWidth/root.clientHeight;cam.updateProjectionMatrix();renderer.setSize(root.clientWidth,root.clientHeight);paint()}
new ResizeObserver(size).observe(root);controls.addEventListener('change',paint)
function frame(i){pose=i;let [c,d,w]=poses[i];controls.target.copy(vec(c));cam.position.copy(controls.target).addScaledVector(new T.Vector3(...d).normalize(),w*1.89/Math.min(1.46,cam.aspect));controls.update()}
function update(){
 const isolate=part.value,x=+spread.value/100
 cam.zoom=1/(1+x*([.36,.66,.92,1.42,1.3,.85][pose]));cam.updateProjectionMatrix()
 for(let m of meshes){
 let n=m.name,g=group(n),scan=n==='Scan',guess=!['Supported','heel','pedals','Firewall','ReturnFit','Bend','Scan'].includes(n)
 m.visible=scan?(mode===1||mode===2):mode!==1&&(est||!guess)&&(isolate?g===isolate:body||g!=='Body')
 m.position.copy(vec(moves[g]||[0,0,0])).add(vec([pose===0?153:103,42,0])).multiplyScalar(x)
 let a=m.material;a.color.set('#'+(mode===3?(guess?'eb9953':'56c8cc'):colors[n]));a.opacity=scan&&mode===2?.29:1;a.transparent=a.opacity<1;a.depthWrite=!a.transparent
 }
 arrows.visible=flow&&est&&mode!==1&&!x&&!isolate
 modes.forEach((b,j)=>b.classList.toggle('on',j===mode));views.forEach((b,j)=>b.classList.toggle('on',j===pose&&!isolate));
 for(let [id,state] of [['est',est],['flow',arrows.visible],['body',body]]){$('#'+id).classList.toggle('on',state);$('#'+id).disabled=mode===1}
 spread.disabled=mode===1||mode===2||!!isolate
 note.textContent=mode===1?'Original merged scan · 1,276,145 triangles · Same camera as the assembly':x?'Exploded for inspection · Return the slider to zero for installed positions.':mode===3?'Teal · scan-supported surfaces      Amber · components with inferred geometry':arrows.visible?'Flow arrows are schematic. Hidden passages and the wastegate bypass are unresolved.':!est?'Estimates hidden · Original hardware fragments, fitted sheets and the measured elbow remain.':isolate?info[isolate]:mode===2?'Translucent scan over the assembly · Rotate and zoom to inspect the fit.':'Drag to orbit · Scroll to zoom · Select a component to isolate it. Hidden surfaces are estimates.'
 paint()
}
function select(){
 modes.forEach((b,i)=>b.onclick=()=>{mode=i;spread.value=0;part.value='';update()})
 views.forEach((b,i)=>b.onclick=()=>{part.value='';spread.value=0;body=i===0||i>=4;frame(i);update()})
 spread.oninput=()=>{flow=false;if(pose>1){frame(1);body=false}update()}
 $('#est').onclick=()=>{est=!est;if(part.value)frame(pose);part.value='';flow=false;update()}
 $('#body').onclick=()=>{body=!body;if(part.value)frame(0);part.value='';update()}
 $('#flow').onclick=()=>{flow=!flow;spread.value=0;part.value='';est=true;if(flow){body=false;frame(1)};update()}
 part.onchange=()=>{mode=0;spread.value=0;flow=false;est=true;let s=part.value;if(!s){body=true;frame(0)}else{
 let box=new T.Box3();for(let m of meshes)if(group(m.name)===s){m.position.set(0,0,0);box.expandByObject(m)}
 box.getCenter(controls.target);cam.position.copy(controls.target).addScaledVector(new T.Vector3(...(s==='Body'?[-1,.7,-.4]:s==='Inlet'||s==='Manifold'?[.28,.34,1]:[-1,.55,-.6])).normalize(),box.getSize(new T.Vector3()).length()*2.45/Math.min(1.32,cam.aspect));controls.update()}
 update()};frame(0);update()
}
async function load(id){
 let s=document.getElementById(id).textContent.trim(),arrays=[];
 for(let i=0;i<s.length;i+=1048576){let b=atob(s.slice(i,i+1048576)),a=new Uint8Array(b.length);for(let j=0;j<b.length;j++)a[j]=b.charCodeAt(j);arrays.push(a)}
 return new Response(new Blob(arrays).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
async function start(){
 const g=await new GLTFLoader().parseAsync(await load('geom'),'');scene.add(g.scene);
 g.scene.traverse(m=>{if(!m.isMesh)return;meshes.push(m);m.geometry.deleteAttribute('color');if(['Turbine','Core','Compressor','Adapter','Inlet','Clamp'].includes(m.name))m.geometry=toCreasedNormals(m.geometry,.6);else m.geometry.computeVertexNormals();m.material=new T.MeshStandardMaterial({side:T.DoubleSide,roughness:.58,metalness:.18})});
 const braid=meshes.find(m=>m.name==='Braid');
 const uv=[];for(let j=0;j<braid.geometry.attributes.position.count;j++)uv.push((j%96)/96,[0,99,102,105][Math.floor(j/96)]/251.3);
 braid.geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 braid.material.onBeforeCompile=shader=>{shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 vec2 p=vec2(vUv.x+vUv.y,vUv.x-vUv.y)*32.;
 vec2 t=fract(p);float g=mod(floor(p.x)+floor(p.y),2.)<1.?t.x:t.y;
 diffuseColor.rgb*=.38+.5*sin(g*3.14159)+.12*cos(g*18.85);`)};braid.material.defines={USE_UV:''};
 size();select()
}start().catch(e=>note.textContent=e.message)
