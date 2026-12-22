#!/usr/bin/env python3
"""Small Rev D1 carrier: existing ADS1115, through-hole passives, FFC breakout."""
import json,html,argparse
from pathlib import Path
from itertools import combinations,product
from collections import defaultdict,Counter
from math import hypot
ROOT=Path(__file__).resolve().parents[1]/'docs/hardware/p4-sensor-carrier'
OUT=ROOT/'build';OUT.mkdir(parents=True,exist_ok=True)
parts={};pads={};boxes={}
def add(ref,value,pins,xy,box,fit=True):
 parts[ref]={'value':value,'pins':pins,'fitted':fit};boxes[ref]=box
 for k,pt in xy.items():pads[ref+'.'+k]=pt

def two(ref,value,a,b,x,y,span=4,fit=True,cap=False):
 w,h=(6,4) if cap else (10.5,4)
 add(ref,value,{'1':a,'2':b},{'1':[x,y],'2':[x+span,y]},[x+span/2-w/5.08,y-h/5.08,x+span/2+w/5.08,y+h/5.08],fit)
def row(ref,value,names,nets,x,y):
 n=len(names);add(ref,value,dict(zip(names,nets)),{v:[x+i,y] for i,v in enumerate(names)},[x-.5,y-.6,x+n-.5,y+.6])
row('P1','wires to gen4-Breakout',['3V3','GND','SDA','SCL','NC','MODE','SPARE'],['3V3','GND','SDA','SCL','NC','MODE','SPARE'],22,2)
row('U1','short wires to existing ADS1115 labels',['VDD','GND','SCL','SDA','ADDR','ALRT','A0','A1','A2','A3'],['3V3','GND','SCL','SDA','GND','NC','ADC0','ADC1','ADC2','NC'],3,2)
for ref,val,nets,x in [('J2','FUEL / pin2 NC',['FUEL','NC'],3),('J3','OIL (leave unplugged)',['OIL','NC'],10),('J4','BRAKE FLUID',['BRAKE_SW','BRAKE_RETURN'],17),('J11','MODE BUTTON',['MODE_SW','GND'],23),('J12','SPARE BUTTON',['SPARE_SW','GND'],27)]:row(ref,val,['1','2'],nets,x,21)
def diode(ref,a,k,x,y,fit=True):
 add(ref,'1N4148-TAP Vishay axial',{'A':a,'K':k},{'A':[x,y],'K':[x+4,y]},[x+2-10.5/5.08,y-4/5.08,x+2+10.5/5.08,y+4/5.08],fit)
diode('D1','3V3','FUEL_BIAS',3,10)
diode('D2','3V3','BRAKE_BIAS',17,10)
diode('D3','3V3','OIL_BIAS',10,10,fit=False)
two('R1','1k ≥0.25W','FUEL_BIAS','FUEL',3,12)
two('R2','100k 1% metal-film','FUEL','ADC0',3,15)
two('R3','100k 1% metal-film','OIL','ADC1',10,15)
two('R4','100k 1% metal-film','BRAKE_SW','ADC2',17,15)
two('R5','1k ≥0.25W','MODE','MODE_SW',23,16)
two('R6','1k ≥0.25W','SPARE','SPARE_SW',23,18)
two('R7','10k ≥0.25W','BRAKE_BIAS','BRAKE_SW',17,12)
two('R8','oil bias TBD — EMPTY','OIL_BIAS','OIL',10,12,fit=False)
two('R9','4.7k only if needed','3V3','SDA',3,8,fit='conditional')
two('R10','4.7k only if needed','3V3','SCL',10,8,fit='conditional')
for i,x in enumerate([3,10,17]):
 two('R'+str(11+i),'1.50k 1% metal-film','ADC'+str(i),'GND',x,17)
 two('C'+str(2+i),'100nF ≥10V','ADC'+str(i),'GND',x,19,span=2,cap=True)
two('R14','330R 1% metal-film','3V3','GND',23,8)
two('R15','2.20k 1% metal-film','BRAKE_RETURN','GND',23,12)
two('C1','100nF ≥10V','3V3','GND',3,4,span=2,cap=True)
GEND=['P1.GND','U1.GND','U1.ADDR','C1.2','C2.2','C3.2','C4.2','R11.2','R12.2','R13.2','R15.2','J11.2','J12.2','R14.2']
PEND=['P1.3V3','U1.VDD','C1.1','R14.1','D1.A','D2.A','D3.A','R9.1','R10.1']
wires=[];tapnets={}
def wire(a,b,net,bus=None,condition=None):
 w={'id':f'W{len(wires)+1:03}','from':a,'to':b,'from_pad':pads[a],'to_pad':pads[b],'net':net}
 if bus:w['continuous_conductor']=bus
 if condition:w['install_if_fitted']=condition
 wires.append(w)
for prefix,net,endpoints,start in [('G','GND',GEND,3),('V','3V3',PEND,20)]:
 for i,e in enumerate(endpoints):
  tap=f'{prefix}{i+1}';pads[tap]=[start+i,6];tapnets[tap]=net
  if i:wire(f'{prefix}{i}',tap,net,prefix+' continuous bus')
 for i,e in enumerate(endpoints):
  ref=e.split('.')[0];condition=ref if ref in ['R8','D3','R9','R10'] else None
  wire(f'{prefix}{i+1}',e,net,condition=condition)
by=defaultdict(list)
for ref,c in parts.items():
 for pin,net in c['pins'].items():by[net].append(ref+'.'+pin)
for net,eps in by.items():
 if net in ['NC','3V3','GND']:continue
 normal=[e for e in eps if e.split('.')[0] not in ['R8','D3','R9','R10']]
 for a,b in zip(normal,normal[1:]):wire(a,b,net)
 if not normal:
  for a,b in zip(eps,eps[1:]):wire(a,b,net,condition='R8')
 else:
  for e in eps:
   if e not in normal:wire(normal[-1],e,net,condition=e.split('.')[0])
# Physical and graph validation independent of rendering.
assert len(pads)==len({tuple(p) for p in pads.values()})
assert all(1<=x<=30 and 1<=y<=22 for x,y in pads.values())
gaps=[]
for (a,A),(b,B) in combinations(boxes.items(),2):
 gap=2.54*hypot(max(A[0]-B[2],B[0]-A[2],0),max(A[1]-B[3],B[1]-A[3],0))
 assert gap>.7,(a,b,gap);gaps.append(gap)
for ep,pt in pads.items():
 ref=ep.split('.')[0]
 for other,b in boxes.items():
  if other!=ref:assert not (b[0]<=pt[0]<=b[2] and b[1]<=pt[1]<=b[3]),(ep,other)
allnets={**{r+'.'+k:v for r,c in parts.items() for k,v in c['pins'].items()},**tapnets}
results=[]
for r9,r10 in product([False,True],repeat=2):
 flags={'R8':False,'D3':False,'R9':r9,'R10':r10}
 active={k:v for k,v in allnets.items() if flags.get(k.split('.')[0],True)}
 graph={k:set() for k in active};ends=defaultdict(set)
 for w in wires:
  if not flags.get(w.get('install_if_fitted'),True):continue
  a,b=w['from'],w['to'];assert active[a]==active[b]==w['net']!='NC'
  graph[a].add(b);graph[b].add(a)
  for ep in [a,b]:ends[ep].add(w.get('continuous_conductor',w['id']))
 assert max(map(len,ends.values()))<=2
 for net in set(active.values()):
  eps={k for k,v in active.items() if v==net}
  if net=='NC':assert all(not graph[e] for e in eps);continue
  todo=[next(iter(eps))];seen=set()
  while todo:
   e=todo.pop()
   if e not in seen:seen.add(e);todo.extend(graph[e]-seen)
  assert seen==eps
 results.append({'R9':r9,'R10':r10,'jumpers':sum(not w.get('continuous_conductor') and flags.get(w.get('install_if_fitted'),True) for w in wires),'max_conductors':max(map(len,ends.values()))})
adc_fault_max=16*1515/(99000+1515)
rail_fault_current_max=3*16/99000+3*50e-6
rail_fault_max=rail_fault_current_max*(330*1.01)
assert adc_fault_max<0.25 and rail_fault_max<0.22
assert (3.465**2)/(330*.99)<.25
temp_factor=1+100e-6*50
adc_temp_max=16*(1500*1.01*temp_factor)/(100000*.99*(1-100e-6*50)+1500*1.01*temp_factor)
rail_temp_max=(3*16/(100000*.99*(1-100e-6*50))+3*50e-6)*(330*1.01*temp_factor)
# Extra resistor-body-temperature headroom up to 125C, not an expanded P4 ambient rating.
body_factor=100e-6*105
adc_body_max=16*(1500*1.01*(1+body_factor))/(100000*.99*(1-body_factor)+1500*1.01*(1+body_factor))
rail_body_max=(3*16/(100000*.99*(1-body_factor))+3*50e-6)*(330*1.01*(1+body_factor))
assert adc_body_max<.25 and rail_body_max<.22
brake_return_min=2200*.99*(1-body_factor)
brake_return_current=16/brake_return_min
brake_return_power=16**2/brake_return_min
assert brake_return_current<.0075 and brake_return_power<.125
assert (3.465**2)/(330*.99*(1-body_factor))<.25
protection_checks={'field_positive_V':16,'brake_carrier_return_A_max':brake_return_current,'R15_W_max':brake_return_power,'bleed_W_at_3_465V_125C_corner':(3.465**2)/(330*.99*(1-body_factor)),'resistor_reference_temperature_C':20,'divider_1pct_ADC_V_max':adc_fault_max,'settled_off_rail_V_max':rail_fault_max,'bleed_W_at_3_465V_initial_tolerance':(3.465**2)/(330*.99),'ADC_V_max_with_100ppm_at_minus20_to70C':adc_temp_max,'off_rail_V_max_with_100ppm_at_minus20_to70C':rail_temp_max,'ADC_V_max_with_resistor_body_to125C':adc_body_max,'off_rail_V_max_with_resistor_body_to125C':rail_body_max,'scope':'ADC/bias branches plus R15-limited carrier brake return. Fuel return remains in vehicle, not carrier. External vehicle fault currents and transient qualification excluded.'}
D={'revision':'D1','board':{'columns':30,'rows':22,'pitch_mm':2.54,'minimum_board_mm':[80,60]},'components':parts,'pads':pads,'boxes':boxes,'wirelist':wires,'tap_nets':tapnets,'checks':{'unique_pads':len(pads),'min_keepout_gap_mm':round(min(gaps),2),'populations':results,'protection_calculation':protection_checks},'limits':'Calculated positive 0..+16V field-signal envelope with intact ground; no negative-fault/load-dump qualification'}
D['external_ground_plan']={'revision':'SG1','required_supply':'regulated non-isolated vehicle 12V-to-5V USB-C; input negative and USB electrical GND common','connections':[['VEHICLE_GROUND','SENDER_EXISTING_GROUND'],['VEHICLE_GROUND','USB_SUPPLY_INPUT_NEG'],['USB_SUPPLY_INPUT_NEG','USB_SUPPLY_OUTPUT_GND'],['USB_SUPPLY_OUTPUT_GND','P4_USB_ELECTRICAL_GND'],['P4_USB_ELECTRICAL_GND','P4_GND'],['P4_GND','GEN4_PAD21'],['GEN4_PAD21','P1.GND'],['P1.GND','CARRIER_GND_BUS'],['CARRIER_GND_BUS','U1.GND']],'no_added_connection':['J2.2','J3.2'],'heavy_load_returns':'existing separate vehicle power-ground paths; never carrier, FFC or USB wiring','status':'specified installation, not evidence actual supply installed or measured'}
(ROOT/'netlist.json').write_text(json.dumps(D,indent=2)+'\n');(OUT/'placement.json').write_text(json.dumps(D,indent=2)+'\n');(ROOT/'checks.json').write_text(json.dumps(D['checks'],indent=2)+'\n')

def svg(mirror=False):
 def xy(pt):return (45+(31-pt[0] if mirror else pt[0])*30,70+pt[1]*30)
 s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1020 820"><style>text{font-family:Arial;fill:var(--foreground,#17242d)}.b{stroke:var(--chart-1,#356da1);fill:none}.p{fill:var(--foreground,#17242d)}</style>']
 s.append(f'<text x="20" y="30" font-size="23">Rev D1 · {"SOLDER SIDE — mirrored" if mirror else "COMPONENT SIDE"}</text>')
 s.append('<text x="20" y="53" font-size="14">Grounded fuel sender: J2 pin2 NC. Brake return uses R15. Diode bands go to K.</text>')
 for x in range(1,31):
  X,Y=xy([x,1]);s.append(f'<text x="{X}" y="83" text-anchor="middle" font-size="11">{x}</text>')
 for y in range(1,23):
  X,Y=xy([1,y]);s.append(f'<text x="27" y="{Y+4}" font-size="12">{y}</text>')
  for x in range(1,31):
   X,Y=xy([x,y]);s.append(f'<circle cx="{X}" cy="{Y}" r="2.5" fill="var(--border,#bec6cc)"/>')
 for ref,b in boxes.items():
  A=xy(b[:2]);B=xy(b[2:]);dash=' stroke-dasharray="5 3"' if parts[ref]['fitted'] is not True else '';s.append(f'<rect class="b" x="{min(A[0],B[0])}" y="{A[1]}" width="{abs(A[0]-B[0])}" height="{B[1]-A[1]}"{dash}/>')
  label={'P1':'P1 → gen4','U1':'U1 → ADS1115','J2':'J2 FUEL','J3':'J3 OIL','J4':'J4 BRAKE','J11':'J11 MODE','J12':'J12 SPARE','R8':'R8 EMPTY','D3':'D3 EMPTY','R9':'R9 4.7k OPT','R10':'R10 4.7k OPT'}.get(ref,ref+' '+parts[ref]['value'].split()[0])
  s.append(f'<text x="{(A[0]+B[0])/2}" y="{(A[1]+B[1])/2-8}" text-anchor="middle" font-size="11">{html.escape(label)}</text>')
 for ep,pt in pads.items():
  X,Y=xy(pt)
  unpopulated=allnets.get(ep)=='NC' or parts.get(ep.split('.')[0],{}).get('fitted') is False
  style='fill="none" stroke="var(--muted-foreground,#82909a)"' if unpopulated else 'class="p"'
  s.append(f'<circle {style} cx="{X}" cy="{Y}" r="4"><title>{html.escape(ep)} C{pt[0]}R{pt[1]}</title></circle>')
 for prefix,num,color in [('G',14,'var(--muted-foreground,#606c77)'),('V',9,'var(--warning,#b87700)')]:
  A=xy(pads[prefix+'1']);B=xy(pads[prefix+str(num)]);s.append(f'<path d="M{A[0]} {A[1]}L{B[0]} {B[1]}" stroke="{color}" stroke-width="5"/>')
 for prefix,num,label in [('G',14,'GND'),('V',9,'3.3 V')]:
  A=xy(pads[prefix+'1']);B=xy(pads[prefix+str(num)]);s.append(f'<text x="{(A[0]+B[0])/2}" y="{A[1]-10}" font-size="13" text-anchor="middle">{label}</text>')
 for ref,c in parts.items():
  for pin in c['pins']:
   X,Y=xy(pads[ref+'.'+pin]);s.append(f'<text x="{X}" y="{Y+14}" text-anchor="middle" font-size="8">{html.escape(pin)}</text>')
 s.append('<text x="20" y="790" font-size="14">Dots mark holes, not fitted parts. Hollow = NC/DNP. Dashed = optional/empty. Bars connect marked taps.</text></svg>');return '\n'.join(s)
for filename,mir in [('component-view.svg',False),('solder-view.svg',True)]: (OUT/filename).write_text(svg(mir))
lines=['# Rev D1 — lightweight protection soldering guide','','**Ground correction:** user confirmed the fuel sender is vehicle-grounded. Keep that ground and leave carrier J2/2 unused. J4/2 now connects to ground only through R15; never bypass R15. This limits the added carrier return path, not all external vehicle fault current.', '','Use isolated-pad perfboard with at least 30 columns × 22 rows on a 2.54 mm grid. The usable hole grid spans 73.66 × 53.34 mm; allow board-edge margin. An 80 × 60 mm blank fits only if it actually has this many holes; a 90 × 70 mm blank is easier to source.','**Soldering release:** the specified bench board can be assembled now. Shared ground is an explicit external power-wiring requirement in [GROUNDING.md](../GROUNDING.md); the hole map is unchanged. Ground-drop checks are post-assembly commissioning, not a request to characterize the known Miata sender before soldering.','Mark C1R1 at upper-left on the component face. It is upper-right on the mirrored solder face. All parts face up; insulated lap-soldered jumpers run below.','',
'P1 connects to the gen4 breakout with SIX wires: 3V3→pad20, GND→21, SDA→6, SCL→7, MODE→10, SPARE→13. P1.NC has NO WIRE. Brake now enters ADS1115 A2; do not connect it to GPIO14/pad5. U1 is a labelled connection row for a short harness to the existing separately supported ADC module.','',
'Fit R1–R7, R11–R15, C1–C4 and D1/D2. R8 and D3 stay empty. R9/R10 fit only if needed. The three 100k/1.50k dividers, the 330Ω bleed and the 2.20k brake-return resistor MUST be 1% metal film, temperature coefficient ≤100ppm/°C, rated −40..+125°C or wider; all resistors ≥¼ W. Use Vishay MRS16000C2201FCT00 (0.4W at70°C) for R15 or an equivalent rated to dissipate at least0.119W at its actual local ambient after derating. Other 1k/10k parts may be 5% and reused. Axial body ≤6.5 ×3 mm, 10.16 mm lead spacing; capacitors 100nF ≥10V, 5.08mm spacing. Use Vishay 1N4148-TAP for the stated leakage budget. The black band goes to its K hole.','',
'## Placement','', '| Part | Value | Hole assignments |','|---|---|---|']
for ref,c in parts.items():lines.append('| '+ref+' | '+c['value']+' | '+'; '.join(f'{k}=C{pads[ref+"."+k][0]}R{pads[ref+"."+k][1]} ({net})' for k,net in c['pins'].items())+' |')
lines+=['','## Underside wiring','','G1–G14 form one continuous ground wire from C3 to C16 on R6. V1–V9 form one continuous 3.3V wire from C20 to C28 on R6. Leave the gap empty. Every other wire is insulated; crossings are NOT joints. The conditional wires touching R8/D3 stay absent. Internal two-conductor checks exclude external pigtail terminations; prepare both wire ends before soldering a shared pad.','', '| Wire | Net | From | To | Condition |','|---|---|---|---|---|']
for w in wires:lines.append('| '+w['id']+' | '+w['net']+' | '+w['from']+' '+str(w['from_pad'])+' | '+w['to']+' '+str(w['to_pad'])+' | '+w.get('continuous_conductor',w.get('install_if_fitted','fit'))+' |')
lines+=['','## Bench checks','','Check continuity and polarity before power, especially the diode bands, divider bottoms and R14 bleed. With the harness unplugged, J2/2 and J3/2 must be unwired; J4/2 to GND must measure about2.2kΩ. After assembly, install the shared-ground power arrangement in [GROUNDING.md](../GROUNDING.md). With power removed verify continuity through the actual electrical ground pins; with power on measure ground offset under load before trusting fuel readings. These are commissioning checks, not pre-solder layout decisions. Use 3.3V current-limited bench power with BOTH display and vehicle disconnected first. For a normal fuel substitute test, connect the resistor between J2/1 and fixture ground/P1.GND, NOT unused J2/2; remove it before positive-fault tests. Local button contacts and carrier/ADC mounting must be isolated from chassis so they do not create a second power-return path. Confirm the ADC module local supply bypass and pull-ups. See [the electrical guide](../README.md) for staged normal-input and positive-fault validation, common-ground/offset checks, firmware gain changes, and the explicit exclusion of negative faults. Never connect actual sensors/switches during fault tests.','']
(OUT/'assembly.md').write_text('\n'.join(lines))
page='<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0;font:14px system-ui;color:var(--foreground,#17242d)}svg{width:100%;height:auto;display:block}button{padding:8px;margin:4px;color:inherit;background:var(--card,#e8eef3);border:1px solid var(--border,#aaa)}p{margin:8px}</style></head><body><p><b>Rev D1: lightweight positive-voltage protection</b> · All added parts are through-hole. Select the board face.</p><button onclick="document.getElementById(\'a\').hidden=false;document.getElementById(\'b\').hidden=true">Component face</button><button onclick="document.getElementById(\'a\').hidden=true;document.getElementById(\'b\').hidden=false">Mirrored solder face</button><div id="a">'+svg(False)+'</div><div id="b" hidden>'+svg(True)+'</div><p>Existing ADC + 12 resistors + 4 capacitors + 2 axial diodes. Brake uses A2; A3 remains spare. No chip adapters.</p></body></html>'
# Presentation-only wire overlay uses the same checked endpoints as the assembly table.
controls='<div class="wire-controls"><label>Pull-ups <select id="wire-pop"><option value="none">Not fitted</option><option value="both">Both fitted</option><option value="R9">R9 only</option><option value="R10">R10 only</option></select></label><label>Zoom <select id="board-zoom"><option value="100">Fit</option><option value="150">150%</option><option value="200">200%</option></select></label><button id="wire-prev">← Previous wire</button><select id="wire-pick" aria-label="Select wire"></select><button id="wire-next">Next wire →</button></div><div id="wire-info" class="wire-info" aria-live="polite"></div>'
page=page.replace('</style>','.wire-controls{display:flex;flex-wrap:wrap;align-items:center;gap:6px}.wire-controls label{display:flex;gap:5px;align-items:center}select{font:inherit;padding:7px;color:inherit;background:var(--card,#e8eef3);border:1px solid var(--border,#aaa)}.wire-info{padding:12px;margin:8px 0;background:var(--card,#e8eef3);border-radius:var(--radius,5px)}#a,#b{overflow:auto}#a svg,#b svg{min-width:650px}</style>')
page=page.replace('<div id="a">',controls+'<div id="a" hidden>').replace('<div id="b" hidden>','<div id="b">')
js=r"""<script>
const wireRows=__WIRES__;
const wirePick=document.getElementById('wire-pick');
let shownWires=[];
const htmlEscape=v=>String(v).replace(/[&<>\"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const holeName=p=>'C'+p[0]+'R'+p[1];
function drawWire(){
 const w=shownWires.find(v=>v.id===wirePick.value);
 for(const [id,mirror] of [['a',false],['b',true]]){
  const drawing=document.querySelector('#'+id+' svg');drawing.querySelector('[data-wire-highlight]')?.remove();
  if(!w)continue;
  const xy=p=>[45+(mirror?31-p[0]:p[0])*30,70+p[1]*30];
  const a=xy(w.from_pad),b=xy(w.to_pad);
  const g=document.createElementNS('http://www.w3.org/2000/svg','g');g.setAttribute('data-wire-highlight','true');
  g.innerHTML='<path d="M'+a[0]+' '+a[1]+' L'+b[0]+' '+b[1]+'" stroke="var(--primary,#156bbc)" stroke-width="4" fill="none"/>'+
  '<circle cx="'+a[0]+'" cy="'+a[1]+'" r="9" fill="none" stroke="var(--destructive,#e04a45)" stroke-width="4"/>'+
  '<circle cx="'+b[0]+'" cy="'+b[1]+'" r="9" fill="none" stroke="var(--success,#27a15b)" stroke-width="4"/>';
  drawing.appendChild(g);
 }
 document.getElementById('wire-info').innerHTML=w?'<b>'+htmlEscape(w.id+' · '+w.net)+'</b><br>From '+htmlEscape(w.from+' · '+holeName(w.from_pad))+' → '+htmlEscape(w.to+' · '+holeName(w.to_pad))+'<br><small>'+(w.continuous_conductor?'Segment of ONE continuous bus wire; do not cut a separate jumper.':'Insulated underside jumper. Highlight shows endpoints, not a required route; crossings are not connections.')+'</small>':'Select a wire to highlight its two exact holes.';
}
function refreshWires(){
 const pop=document.getElementById('wire-pop').value,previous=wirePick.value;
 shownWires=wireRows.filter(w=>!w.install_if_fitted||(['R9','R10'].includes(w.install_if_fitted)&&(pop==='both'||pop===w.install_if_fitted)));
 wirePick.innerHTML='<option value="">Overview</option>'+shownWires.map(w=>'<option value="'+w.id+'">'+htmlEscape(w.id+' · '+w.net)+'</option>').join('');
 wirePick.value=shownWires.some(w=>w.id===previous)?previous:shownWires.find(w=>!w.continuous_conductor).id;
 drawWire();
}
function stepWire(direction){let i=shownWires.findIndex(w=>w.id===wirePick.value);i=Math.max(0,Math.min(shownWires.length-1,i+direction));wirePick.value=shownWires[i].id;drawWire();}
wirePick.onchange=drawWire;document.getElementById('wire-pop').onchange=refreshWires;
document.getElementById('wire-prev').onclick=()=>stepWire(-1);document.getElementById('wire-next').onclick=()=>stepWire(1);
document.getElementById('board-zoom').onchange=e=>{for(const v of document.querySelectorAll('#a svg,#b svg'))v.style.width=e.target.value+'%';};
refreshWires();
</script>"""
page=page.replace('</body>',js.replace('__WIRES__',json.dumps(wires).replace('</','<\\/'))+'</body>')
(OUT/'viewer.html').write_text(page)
print(json.dumps(D['checks'],indent=2))
