import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
const renderer=new T.WebGLRenderer({antialias:true,alpha:true}),scene=new T.Scene(),camera=new T.PerspectiveCamera(35,1,.001,10)
document.body.append(renderer.domElement)
const controls=new OrbitControls(camera,renderer.domElement)
const draw=()=>renderer.render(scene,camera)
controls.addEventListener('change',draw)
onresize=()=>{renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();draw()}
onresize()
scene.add(new T.HemisphereLight(0xffffff,0x8899aa,1.8))
const sun=new T.DirectionalLight(0xfffafa,2);sun.position.set(1,2,1);scene.add(sun)
const views=[
['Corridor',[267,-211,-280],[372,172,428],'Teal shows the folded face. Blue shows a separate recessed patch. The lower flex position is estimated.',true,true],
['Wall',[263,-125,-281],[296,25,65],'The upper face turns back about 19.4°. Toggle Previous plane to see the former cutoff. The irregular edges mark scan coverage.',false,false],
['Profile',[269,-123,-290],[62,6,308],'The bend is near Z −100 mm. The recessed patch is offset toward the rear. No connecting sheet is assumed.',false,false],
['Footwell',[202,-279,-298],[395,-15,590],'The toe board and inner wall come from Footwell 11. Toggle Estimates to inspect the proposed return behind the flex.',true,false]]
new GLTFLoader().parse(Uint8Array.from(atob(document.querySelector('#bytes').textContent),c=>c.charCodeAt(0)).buffer,'',({scene:model})=>{
 scene.add(model)
 model.traverse(o=>{
 if(!o.isMesh&&!o.isPoints)return
 const id=o.isPoints?'scan':o.name==='Firewall'?'old':['FirewallFold','Inset'].includes(o.name)?'walls':['Supported','Curvedstrip'].includes(o.name)?'foot':['ReturnFill','ReturnFit','Inferred'].includes(o.name)?'fill':'pipe'
 if(o.isPoints)o.material=new T.PointsMaterial({color:0xd7edff,size:1.35,sizeAttenuation:false,transparent:true,opacity:.38,depthWrite:false})
 else {o.material.metalness=0;o.material.roughness=.65;o.material.side=T.DoubleSide}
 const input=document.getElementById(id)
 const sync=()=>{o.visible=id==='walls'?!document.getElementById('old').checked:input.checked; draw()}
 input.addEventListener('change',sync)
 if(id==='walls')document.getElementById('old').addEventListener('change',sync)
 sync()
 })
 views.forEach(([name,target,offset,note,pipe,foot],i)=>{
 const b=document.createElement('button');b.textContent=name;document.querySelector('nav').append(b)
 b.onclick=()=>{for(const [key,val] of Object.entries({pipe,foot:foot||name==='Footwell',fill:false,old:false})){const el=document.getElementById(key);el.checked=val;el.dispatchEvent(new Event('change'))}document.querySelectorAll('button').forEach(el=>el.classList.toggle('active',el===b));controls.target.fromArray(target).multiplyScalar(.001);camera.position.fromArray(offset).multiplyScalar(.001).add(controls.target);controls.update();document.querySelector('#note').textContent=note;draw()}
 if(!i)b.click()
 })
},console.error)
