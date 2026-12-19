import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
const renderer=new T.WebGLRenderer({antialias:true,alpha:true}),scene=new T.Scene(),camera=new T.PerspectiveCamera(35,1,.001,10)
document.body.append(renderer.domElement)
const controls=new OrbitControls(camera,renderer.domElement)
const draw=()=>renderer.render(scene,camera)
controls.addEventListener('change',draw)
let fixed=null
onresize=()=>{
const w=fixed?Math.min(innerWidth,innerHeight*4/3):innerWidth,h=fixed?w*.75:innerHeight
Object.assign(renderer.domElement.style,{left:(innerWidth-w)/2+'px',top:(innerHeight-h)/2+'px'})
renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();draw()}
onresize()
scene.add(new T.HemisphereLight(0xffffff,0x8899aa,1.8))
const sun=new T.DirectionalLight(0xfffafa,2);sun.position.set(1,2,1);scene.add(sun)
const views=[
['Corridor',[340,-177,-310],[491,486,414],'Gold shows the covering identified in the photos. Open a photo and drag the slider to compare the wall, elbow and clamp.',true,true,false],
['Green fold',[242,-187,-212],[324,320,-261],'The raised green strip is estimated from the photos. Its right edge joins the scan-fitted recess. Toggle Green fold to compare.',false,true,false],
['Cross rail',[244,-162,-145],[374,259,-120],'Estimated 16 mm square section. The far end is a study cutoff. Photo 3078 shows the rail continuing behind the hoses.',false,true,false],
['Rail corner',[247,-196,2],[552,120,45],'The inferred sheet follows the latest violet rail. Its upper edge is a crop. Depth and attachment are unknown.',false,true,false],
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
 if(o.name==='InferredRailBendUpright'||o.name==='GreenTube'||o.name==='GreenJoin')o.material.flatShading=true;items.push(o)
 })
 function update(){
 const evidence=el('evidence').checked,wall=el('wall').checked,pipe=el('pipe').checked
 const corner=el('corner').checked&&wall&&el('rib').checked&&el('extend').checked
 const latest=el('route').value==='new'
 el('skin').disabled=!(corner&&latest)
 el('guides').firstElementChild.setAttribute('d',latest?'M60.30 87.06L33.07 216.17M44.74 220.06L330.95 308.34':'M56.39 88.63L25.28 225.91M21.78 251.97L247.73 292.01')
 el('guides').style.display=corner&&fixed===photos[3078]?'block':'none'
 for(const o of items){
 const n=o.name
 if(n==='InferredRailSheet'){o.visible=corner&&latest&&el('skin').checked;o.material.color.setHex(evidence?0xbb92ec:0x456d42);continue}
 if(n==='InferredRailBendUpright'||n==='InferredRailRevised'){o.visible=corner&&(latest===(n==='InferredRailRevised'));o.material.color.setHex(0xc68ef7);continue}
 if(o.isPoints){o.visible=el('scan').checked&&(n==='ShieldScan'?el('shield').checked:n==='WallScan'?wall:pipe);continue}
 const shield=n.startsWith('Shield'),panel=/Observed|Bridge|Green/.test(n), context=['Toe','Tunnel'].includes(n)
 const ext=/^Green(Sheet|Tube|Lip|Join)$/.test(n)
 o.visible=(!ext||el('extend').checked)&&(!n.startsWith('Green')||el('rib').checked)&&(shield?el('shield').checked:panel||context?wall:pipe)&&(!/Bridge|ShieldFill/.test(n)||el('fill').checked)
 const estimate=/Green|Estimate|Inferred|Flex|Collar|Braid|Bridge|ShieldFill/.test(n)
 o.material.color.setHex(n.startsWith('Green')?(evidence?0xbb92ec:n==='GreenSheet'?0x456d42:n==='GreenTube'?0x709852:/GreenFold|GreenLip/.test(n)?0x345331:0x5d8649):context?0x637f95:evidence&&estimate?0xe49c4c:evidence&&(panel||shield)?0x33b6ac:shield||n.startsWith("Foil")?0xd2a23c:panel?0x508a70:/Flex|Collar|Braid/.test(n)?0xb99872:/Stud|Sensor|Bung|Hex|Shoulder/.test(n)?0xd7dfe6:0x91a1b3)
 }
 el('legend').innerHTML=evidence?'<b>Violet · photo estimate　Teal · supported panel</b>　<strong>Amber · infill or estimated parts</strong>　Grey · context & hardware':'Drag to orbit · Right-drag to pan · Scroll to zoom'
 draw()
 }
 document.querySelectorAll('input').forEach(o=>o.onchange=update)
 el('route').onchange=()=>{el('corner').checked=true;el('corner').onchange()}
 el('corner').onchange=()=>{if(el('corner').checked)for(const key of ['wall','rib','extend'])el(key).checked=true;update()}
 el('blend').oninput=()=>renderer.domElement.style.opacity=el('blend').value/100
 function setPhoto(id){
 fixed=photos[id];document.body.classList.toggle('fixed',!!fixed);controls.enabled=!fixed
 el('photo').hidden=el('mix').hidden=!fixed
 camera.up.set(0,1,0);camera.fov=35
 renderer.domElement.style.opacity=1
 if(fixed){
 el('photo').src=fixed.url
 camera.fov=2*Math.atan(337.5/fixed.f)*180/Math.PI
 camera.position.fromArray(fixed.pos);camera.up.fromArray(fixed.up).normalize()
 camera.lookAt(camera.position.clone().add(new T.Vector3().fromArray(fixed.forward)))
 el('blend').oninput()
 }
 onresize()
 }
 for(const id of [3077,3078,3076,3081,3080]){
 const b=document.createElement('button');b.textContent='Photo '+id;document.querySelector('nav').append(b)
 b.onclick=()=>{document.querySelectorAll('button').forEach(t=>t.classList.toggle('active',t===b))
 setPhoto(id);for(const key of ['pipe','shield','wall','fill','rib','extend'])el(key).checked=true
 if(id===3078){el('corner').checked=true;el('blend').value=74;el('blend').oninput()}
 if(id===3077||id===3078)el('pipe').checked=false;el('evidence').checked=false;el('note').textContent=id===3078?'IMG_3078 · Latest guide includes an inferred sheet above the rail. Toggle it to compare. The upper edge is a crop.':'IMG_'+id+' · Fixed camera. Slide between the original upload and the registered model. Toggle Side shield to see the added surface.';update();el('legend').textContent='Choose a 3D view to orbit again.'}
 }
 
 views.forEach(([name,target,offset,note,pipe,wall,evidence],i)=>{
 const b=document.createElement('button');b.textContent=name;document.querySelector('nav').append(b)
 b.onclick=()=>{setPhoto(null);if(name==='Rail corner'){for(const key of ['corner','rib','extend'])el(key).checked=true}if(['Green fold','Cross rail'].includes(name)){el('rib').checked=true;el('extend').checked=true;}el('shield').checked=pipe&&wall;for(const [key,val] of Object.entries({pipe,wall,evidence,fill:true}))el(key).checked=val
 document.querySelectorAll('button').forEach(t=>t.classList.toggle('active',t===b))
 controls.target.fromArray(target).multiplyScalar(.001);camera.position.fromArray(offset).multiplyScalar(.001).add(controls.target);controls.update();el('note').textContent=note;update()}
 if(!i)document.querySelectorAll('nav button')[location.hash==='#3078'?1:0].click()
 })
},console.error)
