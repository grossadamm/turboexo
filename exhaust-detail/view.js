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
['Overview',[390,-161,-295],[215,235,205],'The scan covers the elbow and exposed hardware. Each cylinder stops at a study boundary. Its end caps are artificial.'],
['Plug',[382,-140,-333],[53,72,-39],'25.84 mm bung OD. Three visible flats support a regular hex estimate of 18.7 mm across flats. The shoulder and hidden faces are approximate.'],
['O₂ sensor',[354,-187,-249],[56,38,66],'17.65 mm barrel OD over vehicle Y 241–257 mm. Only the straight section is fitted.'],
['Clamp stud',[440,-120,-278],[45,27,79],'7.57 mm visible OD over vehicle Z −134 to −106 mm. Thread size and pitch remain unknown.']]
new GLTFLoader().parse(Uint8Array.from(atob(document.querySelector('#bytes').textContent),c=>c.charCodeAt(0)).buffer,'',({scene:model})=>{
 scene.add(model)
 model.traverse(o=>{
 if(!o.isMesh&&!o.isPoints)return
 const id=o.isPoints?'scan':['Bend','Clamp','Adapter','Flex'].includes(o.name)?'context':'parts'
 if(o.isPoints)o.material=new T.PointsMaterial({color:0xd7edff,size:1.35,sizeAttenuation:false,transparent:true,opacity:.38,depthWrite:false})
 else {o.material.metalness=0;o.material.roughness=.65;o.material.side=T.DoubleSide}
 const input=document.getElementById(id)
 input.addEventListener('change',()=>{o.visible=input.checked;draw()})
 })
 views.forEach(([name,target,offset,note],i)=>{
 const b=document.createElement('button');b.textContent=name;document.querySelector('nav').append(b)
 b.onclick=()=>{document.querySelectorAll('button').forEach(el=>el.classList.toggle('active',el===b));controls.target.fromArray(target).multiplyScalar(.001);camera.position.fromArray(offset).multiplyScalar(.001).add(controls.target);controls.update();document.querySelector('#note').textContent=note;draw()}
 if(!i)b.click()
 })
},console.error)
