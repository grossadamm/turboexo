const refs17=new T.Group(), marks17=new T.Group(),tiers17={fit:true,inferred:true,measured:true}
scene.add(refs17,marks17)
let active17=false,hits17=[],history17=[],preview17=null,start17
const mm17=p=>[p.x,-p.z,p.y].map(x=>x*1000)
const fmt17=p=>mm17(p).map(x=>x.toFixed(2)).join('  ')
const tier17=n=>['Reference','Crop'].includes(meta[n].tier)?'measured':['Fit','Constrained'].includes(meta[n].tier)?'fit':'inferred'
function filter17(){
 for(const n of keys) mesh[n].visible &&= tiers17[tier17(n)]
 scan.visible &&= tiers17.measured;pre.visible &&= tiers17.measured
 for(const cloud of Object.values(clouds))cloud.visible &&= tiers17.measured
 if(pose==='Hardware'&&mode==='Parts')clouds.Hardware.visible=$('#hwCloud').checked&&tiers17.measured
 for(const obj of refs17.children)obj.visible=tiers17[obj.userData.tier]
 if(preview17)preview17.visible=preview17.userData.tier==='mixed'?Object.values(tiers17).every(Boolean):tiers17[preview17.userData.tier]
 if(+spread.value) {refs17.visible=false;marks17.visible=false;if(preview17)preview17.visible=false}
 else refs17.visible=marks17.visible=true
 $('#slice').value=$('#axis').value;$('#station').disabled=!$('#axis').value;$('#station').value=$('#cut').value
}
function dispose17(g){for(const o of [...g.children]){o.geometry.dispose();o.material.dispose();g.remove(o)}}
function clear17(){
 hits17=[];dispose17(marks17);$('#read17').textContent=active17?'Pick two points · reference lines snap to samples.':'Choose two visible surfaces or reference points.';paint()
}
function accept17(p,name){
 if(hits17.length===2)clear17()
 hits17.push({p:p.clone(),name})
 const dot=new T.Points(new T.BufferGeometry().setFromPoints([p]),new T.PointsMaterial({size:10,sizeAttenuation:false,color:0xffde73,depthTest:false,transparent:true}))
 dot.renderOrder=30;marks17.add(dot)
 if(hits17.length===1)$('#read17').textContent=name+'\n'+fmt17(p)
 else{
 const [a,b]=hits17,d=b.p.clone().sub(a.p)
 const rule=new T.Line(new T.BufferGeometry().setFromPoints([a.p,b.p]),new T.LineBasicMaterial({color:0xffde73,depthTest:false,transparent:true}))
 rule.renderOrder=29;marks17.add(rule)
 const dist=(1000*d.length()).toFixed(2)
 $('#read17').textContent=a.name+' → '+name+'\n'+dist+' mm   ΔX Y Z\n'+fmt17(d)
 history17.push([a.name,...mm17(a.p),name,...mm17(b.p),1000*d.length(),...mm17(d)])
 }
 paint()
}
function download17(name,content){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type:'application/octet-stream'}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
function frame17(obj){
 const box=new T.Box3().setFromObject(obj);if(box.isEmpty())return
 const delta=cam.position.clone().sub(C.target).normalize()
 box.getCenter(C.target);cam.position.copy(C.target).addScaledVector(delta,Math.max(.035,box.getSize(new T.Vector3()).length()*1.95/Math.min(1,cam.aspect)))
 C.update();paint()
}
function snapshot17(){
 if(+spread.value){$('#status17').textContent='Reset Explode to measure installed positions.';return false}
 return true
}
function selectable17(){return [scan,...Object.values(mesh),preview17].filter(o=>o?.visible)}
function snap17(e){
 if(!active17||!start17||Math.hypot(e.clientX-start17[0],e.clientY-start17[1])>4||!snapshot17())return
 const r=R.domElement.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top
 let best=9,hit=null
 for(const o of refs17.children)if(o.visible&&o.material.opacity>.1){
  for(const p of o.userData.samples){
   if(!R.clippingPlanes.every(pl=>pl.distanceToPoint(p)>=0))continue
   const a=p.clone().project(cam);if(Math.abs(a.z)>1)continue
   const dist=Math.hypot(x-(a.x+1)*r.width/2,y-(1-a.y)*r.height/2)
   if(dist<best){best=dist;hit=[p,o.name]}
  }
 }
 if(hit)return accept17(...hit)
 const ray=new T.Raycaster();ray.setFromCamera({x:x/r.width*2-1,y:1-y/r.height*2},cam)
 const surface=ray.intersectObjects(selectable17(),false).find(h=>R.clippingPlanes.every(p=>p.distanceToPoint(h.point)>=0))
 if(surface)accept17(surface.point,surface.object.name)
 else $('#status17').textContent='Pick a visible triangle or an axis sample. Raw points are display only.'
}
function export17(){
 if(!snapshot17())return
 const axis=$('#axis').value,station=+$('#cut').value
 if(!axis){$('#status17').textContent='Choose X, Y or Z and a station first.';return}
 let rows=['0','SECTION','2','HEADER','9','$INSUNITS','70','4','0','ENDSEC','0','SECTION','2','ENTITIES'],count=0
 const d='XYZ'.indexOf(axis),uv=[[1,2],[0,2],[0,1]][d]
 for(const ob of selectable17()){
  const g=ob.geometry,pos=g.attributes.position,index=g.index,pt=new T.Vector3(),layer=ob.name.replace(/[^a-zA-Z0-9_-]/g,'_')
  ob.updateMatrixWorld()
  const v=new Float64Array(3*pos.count)
  for(let j=0;j<pos.count;j++){pt.fromBufferAttribute(pos,j).applyMatrix4(ob.matrixWorld);v[3*j]=pt.x*1000;v[3*j+1]=-pt.z*1000;v[3*j+2]=pt.y*1000}
  for(let j=0;j<(index?index.count:pos.count);j+=3){
   const a=3*(index?index.getX(j):j),b=3*(index?index.getX(j+1):j+1),c=3*(index?index.getX(j+2):j+2)
   if((v[a+d]<station)===(v[b+d]<station)&&(v[a+d]<station)===(v[c+d]<station))continue
   let pts=[]
   for(const [s,t] of [[a,b],[b,c],[c,a]])if((v[s+d]<station)!==(v[t+d]<station)){
    const ratio=(station-v[s+d])/(v[t+d]-v[s+d])
    pts.push(uv.map(k=>(v[s+k]+ratio*(v[t+k]-v[s+k])).toFixed(5)))
   }
   if(pts.length===2&&pts[0].join()!=pts[1].join()){count++;rows.push('0','LINE','8',layer,'10',pts[0][0],'20',pts[0][1],'11',pts[1][0],'21',pts[1][1])}
  }
 }
 $('#status17').textContent=count+' segments · '+uv.map(i=>'XYZ'[i]).join(' / ')+' mm · visible meshes'
 if(count)download17('Section-'+axis+station+'.dxf',rows.concat('0','ENDSEC','0','EOF','').join('\r\n'))
}
function init17(){
 const canvas=R.domElement
 canvas.addEventListener('pointerdown',e=>start17=[e.clientX,e.clientY])
 canvas.addEventListener('pointerup',snap17)
 $('#ruler').onclick=()=>{active17=!active17;$('#ruler').classList.toggle('on',active17);canvas.style.cursor=active17?'crosshair':'';clear17()}
 $('#undo17').onclick=clear17
 $('#save17').onclick=()=>{if(!history17.length){$('#status17').textContent='No measurements yet.';return}
 download17('Measurements.csv','from,x1,y1,z1,to,x2,y2,z2,length_mm,dx,dy,dz\n'+history17.map(row=>row.map(x=>JSON.stringify(x)).join(',')).join('\n'))}
 for(const el of document.querySelectorAll('#tiers input'))el.onchange=()=>{tiers17[el.value]=el.checked;refresh()}
 const refs=$('#refs'),part=$('#model17'),feature=$('#feature17')
 for(const k of Object.keys(cadData.lines))refs.add(new Option(k,k))
 for(const [i,v] of cadData.models.entries())part.add(new Option(v.label,''+i))
 refs.onchange=()=>{
  dispose17(refs17);feature.length=1;clear17()
  for(const [i,line] of (cadData.lines[refs.value]||[]).entries()){
   const pts=line.points.map(xyz)
   const obj=new T.Line(new T.BufferGeometry().setFromPoints(pts),new T.LineBasicMaterial({color:({fit:0x6fd9ff,measured:0x65ffbf,inferred:0xffaa46})[line.tier],depthTest:false,depthWrite:false,transparent:true,opacity:.94}))
   obj.userData={samples:pts,tier:line.tier};obj.name=line.name;obj.renderOrder=16;refs17.add(obj);feature.add(new Option(line.name,''+i))
  }
  if(refs.value) {cleanClip();resetSpread();frame17(refs17)}
  refresh()
 }
 feature.onchange=()=>{refs17.children.forEach((o,i)=>o.material.opacity=feature.value===''||+feature.value===i?1:.09);paint()}
 $('#use17').onclick=()=>{
   const o=refs17.children[feature.value];if(!o?.visible||!snapshot17()){$('#status17').textContent='Choose a visible, open feature first.';return}
   const pts=o.userData.samples;if(pts[0].distanceTo(pts.at(-1))<.000001){$('#status17').textContent='Closed profile. Use Measure to pick samples.';return}
   clear17();accept17(pts[0],o.name);accept17(pts.at(-1),o.name)
 }
 $('#frame17').onclick=()=>frame17(preview17||refs17)
 $('#solo17').onclick=()=>{mode='Parts';choose([]);frame17(preview17||refs17)}
 part.onchange=()=>{
  if(preview17){scene.remove(preview17);preview17.geometry.dispose();preview17.material.dispose();preview17=null}
  const info=cadData.models[part.value],link=$('#file17');link.hidden=!info
  if(info){
   link.href=info.path;link.download=info.path.split('/').at(-1)
   if(info.v?.length){
    const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(info.v,3));geo.setIndex(info.f);geo.computeVertexNormals()
    preview17=new T.Mesh(geo,new T.MeshStandardMaterial({color:info.tier==='inferred'?0xffab5d:0x50e7ca,side:T.DoubleSide,roughness:.6,polygonOffset:true,polygonOffsetUnits:-2,polygonOffsetFactor:-1}))
    preview17.name=info.label;preview17.userData.tier=info.tier;scene.add(preview17);cleanClip();resetSpread();frame17(preview17)
   }
   $('#status17').textContent=info.label+' · '+info.tier+(info.v?.length?' · STEP display mesh':' · Curves only. Download STEP.')
  }
  refresh()
 }
 const axis=$('#axis'),station=$('#station'),cut=$('#cut')
 cut.step=.1
 const original=axis.onchange;axis.onchange=()=>{original();station.disabled=!axis.value;$('#slice').value=axis.value;station.value=cut.value}
 $('#slice').onchange=()=>{axis.value=$('#slice').value;axis.onchange()}
 station.onchange=()=>{if(!axis.value)return;cut.value=station.value;station.value=cut.value;clip()}
 cut.oninput=()=>{station.value=cut.value;clip()}
 $('#export17').onclick=export17
 const reset=$('#reset').onclick
 $('#reset').onclick=()=>{for(const el of document.querySelectorAll('#tiers input'))el.checked=tiers17[el.value]=true
 refs.value='';refs.onchange();part.value='';part.onchange();if(active17)$('#ruler').click();reset()}
}
