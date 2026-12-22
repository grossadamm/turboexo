#!/usr/bin/env python3
"""Small Rev C carrier: existing ADS1115, through-hole passives, FFC breakout."""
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
row('P1','wires to gen4-Breakout',['3V3','GND','SDA','SCL','BRAKE','MODE','SPARE'],['3V3','GND','SDA','SCL','BRAKE','MODE','SPARE'],15,2)
row('U1','short wires to existing ADS1115 labels',['VDD','GND','SCL','SDA','ADDR','ALRT','A0','A1','A2','A3'],['3V3','GND','SCL','SDA','GND','NC','ADC0','ADC1','NC','NC'],3,2)
for ref,val,nets,x in [('J2','FUEL',['FUEL','GND'],3),('J3','OIL (leave unplugged)',['OIL','NC'],8),('J4','BRAKE FLUID',['BRAKE_SW','GND'],13),('J11','MODE BUTTON',['MODE_SW','GND'],18),('J12','SPARE BUTTON',['SPARE_SW','GND'],22)]:row(ref,val,['1','2'],nets,x,17)
two('R1','1k ≥0.25W','3V3','FUEL',3,10)
two('R2','1k ≥0.25W','FUEL','ADC0',3,13)
two('R3','1k ≥0.25W','OIL','ADC1',9,13)
two('R4','1k ≥0.25W','BRAKE','BRAKE_SW',16,12)
two('R5','1k ≥0.25W','MODE','MODE_SW',16,14)
two('R6','1k ≥0.25W','SPARE','SPARE_SW',16,8)
two('R7','10k ≥0.25W','3V3','BRAKE',16,10)
two('R8','oil bias TBD — EMPTY','3V3','OIL',9,10,fit=False)
two('R9','4.7k only if needed','3V3','SDA',3,8,fit='conditional')
two('R10','4.7k only if needed','3V3','SCL',9,8,fit='conditional')
two('C1','100nF ≥10V','3V3','GND',3,4,span=2,cap=True)
two('C2','100nF ≥10V','FUEL','GND',3,15,span=2,cap=True)
two('C3','100nF ≥10V','OIL','GND',9,15,span=2,cap=True)
GEND=['P1.GND','U1.GND','U1.ADDR','C1.2','C2.2','C3.2','J2.2','J4.2','J11.2','J12.2']
PEND=['P1.3V3','U1.VDD','C1.1','R1.1','R7.1','R8.1','R9.1','R10.1']
wires=[];tapnets={}
def wire(a,b,net,bus=None,condition=None):
 w={'id':f'W{len(wires)+1:03}','from':a,'to':b,'from_pad':pads[a],'to_pad':pads[b],'net':net}
 if bus:w['continuous_conductor']=bus
 if condition:w['install_if_fitted']=condition
 wires.append(w)
for prefix,net,endpoints,start in [('G','GND',GEND,3),('V','3V3',PEND,16)]:
 for i,e in enumerate(endpoints):
  tap=f'{prefix}{i+1}';pads[tap]=[start+i,6];tapnets[tap]=net
  if i:wire(f'{prefix}{i}',tap,net,prefix+' continuous bus')
 for i,e in enumerate(endpoints):
  ref=e.split('.')[0];condition=ref if ref in ['R8','R9','R10'] else None
  wire(f'{prefix}{i+1}',e,net,condition=condition)
by=defaultdict(list)
for ref,c in parts.items():
 for pin,net in c['pins'].items():by[net].append(ref+'.'+pin)
for net,eps in by.items():
 if net in ['NC','3V3','GND']:continue
 normal=[e for e in eps if e.split('.')[0] not in ['R8','R9','R10']]
 for a,b in zip(normal,normal[1:]):wire(a,b,net)
 for e in eps:
  if e not in normal:wire(normal[-1],e,net,condition=e.split('.')[0])
# Physical and graph validation independent of rendering.
assert len(pads)==len({tuple(p) for p in pads.values()})
assert all(1<=x<=24 and 1<=y<=18 for x,y in pads.values())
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
 flags={'R8':False,'R9':r9,'R10':r10}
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
D={'revision':'C','board':{'columns':24,'rows':18,'pitch_mm':2.54,'minimum_board_mm':[65,49]},'components':parts,'pads':pads,'boxes':boxes,'wirelist':wires,'tap_nets':tapnets,'checks':{'unique_pads':len(pads),'min_keepout_gap_mm':round(min(gaps),2),'populations':results},'limits':'isolated passive sensor circuits only; NOT a battery-voltage protected interface'}
(ROOT/'netlist.json').write_text(json.dumps(D,indent=2)+'\n');(OUT/'placement.json').write_text(json.dumps(D,indent=2)+'\n');(ROOT/'checks.json').write_text(json.dumps(D['checks'],indent=2)+'\n')

def svg(mirror=False):
 def xy(pt):return (45+(25-pt[0] if mirror else pt[0])*30,70+pt[1]*30)
 s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 690"><style>text{font-family:Arial;fill:var(--foreground,#17242d)}.b{stroke:var(--chart-1,#356da1);fill:none}.p{fill:var(--foreground,#17242d)}</style>']
 s.append(f'<text x="20" y="30" font-size="23">Rev C · {"SOLDER SIDE — mirrored" if mirror else "COMPONENT SIDE"}</text>')
 s.append('<text x="20" y="53" font-size="14">Same hole coordinates on both faces. Oil bias R8 empty. R9/R10 conditional.</text>')
 for x in range(1,25):
  X,Y=xy([x,1]);s.append(f'<text x="{X}" y="83" text-anchor="middle" font-size="11">{x}</text>')
 for y in range(1,19):
  X,Y=xy([1,y]);s.append(f'<text x="27" y="{Y+4}" font-size="12">{y}</text>')
  for x in range(1,25):
   X,Y=xy([x,y]);s.append(f'<circle cx="{X}" cy="{Y}" r="2.5" fill="var(--border,#bec6cc)"/>')
 for ref,b in boxes.items():
  A=xy(b[:2]);B=xy(b[2:]);s.append(f'<rect class="b" x="{min(A[0],B[0])}" y="{A[1]}" width="{abs(A[0]-B[0])}" height="{B[1]-A[1]}"/>')
  label={'P1':'P1 → gen4','U1':'U1 → ADS1115','J2':'J2 FUEL','J3':'J3 OIL','J4':'J4 BRAKE','J11':'J11 MODE','J12':'J12 SPARE','R8':'R8 EMPTY'}.get(ref,ref+' '+parts[ref]['value'].split()[0])
  s.append(f'<text x="{(A[0]+B[0])/2}" y="{(A[1]+B[1])/2-8}" text-anchor="middle" font-size="11">{html.escape(label)}</text>')
 for ep,pt in pads.items():
  X,Y=xy(pt);s.append(f'<circle class="p" cx="{X}" cy="{Y}" r="4"><title>{html.escape(ep)} C{pt[0]}R{pt[1]}</title></circle>')
 for prefix,num,color in [('G',10,'var(--muted-foreground,#606c77)'),('V',8,'var(--warning,#b87700)')]:
  A=xy(pads[prefix+'1']);B=xy(pads[prefix+str(num)]);s.append(f'<path d="M{A[0]} {A[1]}L{B[0]} {B[1]}" stroke="{color}" stroke-width="5"/>')
 for prefix,num,label in [('G',10,'GND'),('V',8,'3.3 V')]:
  A=xy(pads[prefix+'1']);B=xy(pads[prefix+str(num)]);s.append(f'<text x="{(A[0]+B[0])/2}" y="{A[1]-10}" font-size="13" text-anchor="middle">{label}</text>')
 for ref,c in parts.items():
  for pin in c['pins']:
   X,Y=xy(pads[ref+'.'+pin]);s.append(f'<text x="{X}" y="{Y+14}" text-anchor="middle" font-size="8">{html.escape(pin)}</text>')
 s.append('<text x="20" y="661" font-size="14">Black dots are occupied pads. Bus bars join only their own row of marked taps.</text></svg>');return '\n'.join(s)
for filename,mir in [('component-view.svg',False),('solder-view.svg',True)]: (OUT/filename).write_text(svg(mir))
lines=['# Rev C — simple carrier soldering guide','','Use isolated-pad perfboard with at least 24 columns × 18 rows on a 2.54 mm grid (about 65 × 49 mm minimum; a 70 × 50 mm blank is convenient).','Mark C1R1 at the upper-left of the component face. On the mirrored solder face that same hole is upper-right. All parts face up; lap-solder insulated wires underneath.','',
'P1 and U1 are labelled solder-pad rows; headers are optional. P1 takes seven wires from the gen4 breakout. U1 takes short wires (preferably ≤50 mm) to the existing ADC module, separately supported. Reuse its socket on the module end if desired. No module-body dimensions or orientation are assumed. Confirm the ADC already has its local VDD bypass capacitor; C1 is the carrier bypass.','',
'Fit only R1–R7 and C1–C3 initially. R8 stays empty. Add R9/R10 only if measured I²C pull-ups require them. Keep the oil sender unplugged. Reuse the old two-pin headers for J2/J3/J4/J11/J12 if undamaged. Resistors may be 5% and ≥¼ W, body ≤6.5 × 3 mm; bend to 10.16 mm spacing. Capacitors are 100 nF nonpolar ceramic ≥10 V, body ≤6 × 4 mm, 5.08 mm lead spacing.','',
'## Placement','', '| Part | Value | Hole assignments |','|---|---|---|']
for ref,c in parts.items():lines.append('| '+ref+' | '+c['value']+' | '+'; '.join(f'{k}=C{pads[ref+"."+k][0]}R{pads[ref+"."+k][1]} ({net})' for k,net in c['pins'].items())+' |')
lines+=['','## Underside wiring','','Make G1–G10 one continuous ground wire across C3–C12 on R6; V1–V8 one continuous 3.3 V wire across C16–C23 on R6. Leave the gap between the two bars empty. Solder at each named tap. Use insulated wires for every other connection; crossings are not joints. Cover the checked bars with insulating tape.','', 'The two optional pull-up resistors each add two wires. All wires touching R8 remain absent. Keep bare ends short; prepare all ends that share a pad before heating it. The two-conductor check counts internal wires only. External P1/U1 pigtails add their own terminations: place those leads from the component face or use headers, with internal lap joints below. Do not force multiple leads through one hole.','', '| Wire | Net | From | To | Condition |','|---|---|---|---|---|']
for w in wires:lines.append('| '+w['id']+' | '+w['net']+' | '+w['from']+' '+str(w['from_pad'])+' | '+w['to']+' '+str(w['to_pad'])+' | '+w.get('continuous_conductor',w.get('install_if_fitted','fit'))+' |')
lines+=['','## Before power','','Check each net against the wire list, and check that the ground and 3.3 V bars are not shorted. Check U1 labels rather than a guessed module pin orientation. Verify gen4 pad20 really supplies 3.3 V before connecting it. No 5 V or raw vehicle-voltage lead connects to this board. Use a current-limited 3.3 V bench supply first with the display/vehicle disconnected. Confirm the old fuel/PCM/gauge excitation is isolated and the brake input is a dry contact before vehicle wiring.','']
(OUT/'assembly.md').write_text('\n'.join(lines))
page='<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0;font:14px system-ui;color:var(--foreground,#17242d)}svg{width:100%;height:auto;display:block}button{padding:8px;margin:4px;color:inherit;background:var(--card,#e8eef3);border:1px solid var(--border,#aaa)}p{margin:8px}</style></head><body><p><b>Rev C: simple hand-soldered carrier</b> · Select the face. Coordinates identify the same holes.</p><button onclick="document.getElementById(\'a\').hidden=false;document.getElementById(\'b\').hidden=true">Component face</button><button onclick="document.getElementById(\'a\').hidden=true;document.getElementById(\'b\').hidden=false">Mirrored solder face</button><div id="a">'+svg(False)+'</div><div id="b" hidden>'+svg(True)+'</div><p>Existing ADC + 7 fitted resistors + 3 capacitors. Spare channels stay unconnected. No chip adapters.</p></body></html>'
(OUT/'viewer.html').write_text(page)
print(json.dumps(D['checks'],indent=2))
