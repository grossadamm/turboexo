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
['Corridor',[288,-243,-293],[470,190,550],'The new wall follows the inside scan down to the toe board. The lower flex route remains estimated.',true,true,false],
['Inside',[234,-269,-301],[-680,25,-215],'Cockpit side. The recessed strip runs beside the tunnel. The sloped face rises from the shelf at the toe board.',false,true,true],
['Behind flex',[246,-254,-300],[605,65,197],'Toggle Wall infill to isolate scan support on the new panel. The blue toe board and tunnel are earlier context.',false,true,true],
['Clamp',[434,-145,-282],[200,122,104],'The stud now meets the clamp through a simplified mounting sleeve. Toggle Scan to compare the exposed shaft and latch.',true,false,true],
['Bungs',[364,-164,-296],[110,225,190],'The sensor and plug seats meet the bend. The hidden bases and weld profiles are approximate.',true,false,true],
['Profile',[268,-247,-260],[80,45,660],'The inside and engine-side faces constrain one layout surface. It does not resolve material thickness or heat shielding.',true,true,true]]
const el=id=>document.getElementById(id)
new GLTFLoader().parse(Uint8Array.from(atob(el('bytes').textContent),c=>c.charCodeAt(0)).buffer,'',({scene:model})=>{
 scene.add(model)
 const items=[]
 model.traverse(o=>{
 if(!o.isMesh&&!o.isPoints)return
 if(o.isPoints)o.material=new T.PointsMaterial({color:0xffeff0,size:1.6,sizeAttenuation:false,transparent:true,opacity:.58,depthWrite:false})
 else {o.material=new T.MeshStandardMaterial({roughness:.62,side:T.DoubleSide,vertexColors:false})}
 items.push(o)
 })
 function update(){
 const evidence=el('evidence').checked,wall=el('wall').checked,pipe=el('pipe').checked
 for(const o of items){
 const n=o.name
 if(o.isPoints){o.visible=el('scan').checked&&(n==='WallScan'?wall:pipe);continue}
 const panel=['Observed','Bridge'].includes(n), context=['Toe','Tunnel'].includes(n)
 o.visible=(panel||context?wall:pipe)&&(n!=='Bridge'||el('fill').checked)
 const estimate=/Estimate|Inferred|Flex|Collar|Braid|Bridge/.test(n)
 o.material.color.setHex(context?0x637f95:evidence&&estimate?0xe49c4c:panel?0x33b6ac:/Flex|Collar|Braid/.test(n)?0xb99872:/Stud|Sensor|Bung|Hex|Shoulder/.test(n)?0xd7dfe6:0x91a1b3)
 }
 el('legend').innerHTML=evidence?'<b>Teal · supported panel</b>　<strong>Amber · infill or estimated parts</strong>　Grey · context & hardware':'Drag to orbit · Right-drag to pan · Scroll to zoom'
 draw()
 }
 document.querySelectorAll('input').forEach(o=>o.onchange=update)
 views.forEach(([name,target,offset,note,pipe,wall,evidence],i)=>{
 const b=document.createElement('button');b.textContent=name;document.querySelector('nav').append(b)
 b.onclick=()=>{for(const [key,val] of Object.entries({pipe,wall,evidence,fill:true}))el(key).checked=val
 document.querySelectorAll('button').forEach(t=>t.classList.toggle('active',t===b))
 controls.target.fromArray(target).multiplyScalar(.001);camera.position.fromArray(offset).multiplyScalar(.001).add(controls.target);controls.update();el('note').textContent=note;update()}
 if(!i)b.click()
 })
},console.error)
