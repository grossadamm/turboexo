from pathlib import Path
import subprocess,os
s=Path(__file__).resolve().parents[1];v=s/'viewer'
base=s.parent/'Master assembly 19/Build/master19'
os.chdir(s)
template=(base/'smoke.mjs').read_text()
head=template.split('const $=')[0].replace('Master assembly 19/','CAD study 19/').replace('return {append()','return {style:{},add(){},click(){this.onclick()},value:"",append()').replace('document={','document={querySelectorAll(){return tierInputs},').replace('domElement={}', 'domElement={addEventListener(){},style:{}}')
head=head.replace("fs.readFileSync('route.json')","fs.readFileSync('../Master assembly 19/Build/master19/route.json')").replace("fs.readFileSync('cloud.json')","fs.readFileSync('viewer/cloud.json')")
head+="""
const tierInputs=['fit','measured','inferred'].map(value=>({value,checked:true}))
class Option{}
const cadData=JSON.parse(html.split('<script>const cadData=')[1].split(';\\n')[0])
html=null
"""
app='const $='+(v/'app.js').read_text().split('const $=')[1].split('window.onresize=size;')[0].replace('new T.WebGLRenderer','new StubRenderer')
tail='await init()'+template.split('await init()')[-1]
tail+="""
$('#reset').click()
for(const n of Object.keys(cadData.lines)){$('#refs').value=n;$('#refs').onchange();if(!refs17.children.length)throw Error(n)}
$('#refs').value='dash';$('#refs').onchange();$('#feature17').value='8';$('#use17').click()
if(!$('#read17').textContent.includes('99.07'))throw Error($('#read17').textContent)
$('#solo17').click();if(selectable17().length)throw Error('Solo CAD')
$('#frame17').click()
for(let i=0;i<cadData.models.length;i++){$('#model17').value=''+i;$('#model17').onchange();if(cadData.models[i].v && !preview17)throw Error('CAD')}
if(history17.length!==1)throw Error('measure history')
$('#reset').click();$('#steer14').click();$('#slice').value='X';$('#slice').onchange();$('#station').value=-200;$('#station').onchange()
download17=(name,text)=>fs.writeFileSync('viewer/section-test.dxf',text)
export17();console.log($('#status17').textContent)
tierInputs[0].checked=false;tierInputs[0].onchange();if(mesh.ColumnOuter.visible)throw Error('tier filter')
$('#reset').click();$('#quickHardware').click()
if(mesh.HotSideClamp.visible||!clouds.Hardware.visible||clouds.Hardware.geometry.attributes.position.count!==270822||selectable17().length!==12)throw Error('hardware count')
for(const id of ['hwPlug','hwSensor','hwStud'])$('#'+id).click()
tierInputs[2].checked=false;tierInputs[2].onchange();if(selectable17().length!==7)throw Error('hardware separation')
$('#hwInstalled').checked=true;$('#hwInstalled').onchange();if(mesh.HotSideClamp.visible||selectable17().length<30)throw Error('installed')
console.log('Hardware OK',joints.Hardware.length,clouds.Hardware.geometry.attributes.position.count)
console.log('CAD references, pitch, STEP meshes, section and visibility OK')
"""
(v/'test.mjs').write_text(head+app+tail)
env=dict(os.environ,D=str(s.parent),NODE_PATH=str(base.parent/'node_modules'))
subprocess.run([str(base.parent/'node_modules/.bin/esbuild'),'viewer/test.mjs','--bundle','--platform=node','--format=esm','--outfile=viewer/run.mjs'],env=env,check=True)
subprocess.run(['node','--max-old-space-size=6500','viewer/run.mjs'],env=env,check=True)
import ezdxf
doc=ezdxf.readfile('viewer/section-test.dxf')
assert len(doc.modelspace())>50
print('DXF read back',len(doc.modelspace()))
