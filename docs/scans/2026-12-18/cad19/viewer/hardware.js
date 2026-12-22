function installHardware(){
 const band=mesh.SeatVBandInferredEnvelope.material
 band.transparent=true;band.opacity=.32;band.depthWrite=false
 const original=$('#jHardware').onclick
 const pts=clouds.Hardware
 pts.material.color.set(0xb6c9dd);pts.material.transparent=true;pts.material.opacity=.62;pts.material.size=1.35
 const presets={
 hwAssembly:[[394,280,-155],[.38,.64,.67],.102],
 hwPlug:[[382,332,-144],[.24,.50,.87],.031],
 hwSensor:[[355,243,-185],[.92,.33,.22],.052],
 hwStud:[[439,278,-125],[.34,.34,.87],.038]}
 for(const [id,[p,v,r]] of Object.entries(presets))$('#'+id).onclick=()=>{
   $('#refs').value='';$('#refs').onchange();$('#model17').value='';$('#model17').onchange()
   if(!$('#hwInstalled').checked){original();choose(joints.Hardware)}
   else {cleanClip();mode='Parts';defaults();view('Hardware')}
   C.target.copy(xyz(p));cam.position.fromArray(v).normalize().multiplyScalar(r/.29/Math.min(1,cam.aspect)).add(C.target);C.update();refresh()
 }
 $('#jHardware').onclick=()=>$('#hwAssembly').click()
 $('#hwInstalled').onchange=()=>$('#hwAssembly').click()
 $('#hwCloud').onchange=()=>refresh()
 $('#quickHardware').onclick=()=>{$('#hwInstalled').checked=false;$('#hwCloud').checked=true;$('#hwAssembly').click()}
}
