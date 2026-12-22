#!/usr/bin/env python3
"""Independent pin/net audit of the emitted build data, not generator internals."""
import json
from pathlib import Path
from collections import defaultdict,Counter
root=Path(__file__).resolve().parents[1]/'docs/hardware/p4-sensor-carrier'
n=json.loads((root/'netlist.json').read_text())
p=json.loads((root/'build/placement.json').read_text())
net={};pad={}
for ref,c in n['components'].items():
 q=p['components'][ref]
 if c['fitted'] is False:
  assert not q['pins'];continue
 assert set(q['pins'])==set(c['pins'])
 for pin,name in c['pins'].items():
  ep=f'{ref}.{pin}';net[ep]=name;pad[ep]=tuple(q['pins'][pin])
for ep,xy in p['distribution_taps'].items():
 net[ep]='GND' if ep.startswith('G_') else 'HOST_3V3';pad[ep]=tuple(xy)
assert len(pad)==len(set(pad.values())), 'overlapping electrical pads'
for ep,xy in p['adapter_unused_pads'].items():
 assert tuple(xy) not in pad.values();pad[ep]=tuple(xy);net[ep]='NC'
assert len(pad)==len(set(pad.values()))
assert all(1<=x<=61 and 1<=y<=38 for x,y in pad.values())
expected_h4={1:'HOST_5V',2:'HOST_5V',3:'GND',4:'GND',17:'DIG1',18:'DIG2',19:'REPLAY',20:'SPARE_BTN',21:'MODE',22:'BRIGHTNESS',23:'P4_TX',24:'P4_RX',25:'SDA',26:'SCL',28:'BRAKE'}
assert n['components']['J1']['pins']=={str(i):expected_h4.get(i,'NC') for i in range(1,31)}
# Every adapter map is checked from its emitted physical pin positions.
for fp,desc in p['footprints'].items():
 pts=desc['pads'];kind=desc['kind']
 if kind=='IPC0142':
  for a,b in [('2','1'),('3','3'),('6','4'),('7','6')]:assert pts[a]['electrical_pin']==f'{fp}.{b}'
  assert abs(pts['1']['at'][0]-pts['8']['at'][0])==6
  assert all(pts[x]['electrical_pin'] is None for x in ['1','4','5','8'])
 if kind=='PA0005':
  assert all(pts[str(i)]['electrical_pin']==f'U2.{i}' for i in range(1,17))
  assert abs(pts['1']['at'][0]-pts['16']['at'][0])==3
 if kind=='DA-SOT23-3-X2':
  upper=pts['L1']['electrical_pin'].split('.')[0];lower=pts['L3']['electrical_pin'].split('.')[0]
  assert pts['L1']['electrical_pin']==upper+'.K' and pts['R2']['electrical_pin']==upper+'.A'
  assert pts['L3']['electrical_pin']==lower+'.A' and pts['R4']['electrical_pin']==lower+'.K'
  assert all(pts[x]['electrical_pin'] is None for x in ['L2','L4','R1','R3'])
for pull_sda,pull_scl in [(False,False),(False,True),(True,False),(True,True)]:
 installed={'R_SDA':pull_sda,'R_SCL':pull_scl}
 active={ep for ep in net if installed.get(ep.split('.')[0],True)}
 graph={ep:set() for ep in active};counts=defaultdict(set)
 for w in p['wirelist']:
  if not installed.get(w.get('install_if_fitted'),True):continue
  a,b=w['from'],w['to'];assert a!=b
  assert tuple(w['from_pad'])==pad[a] and tuple(w['to_pad'])==pad[b]
  assert net[a]==net[b]==w['net'] and net[a]!='NC'
  graph[a].add(b);graph[b].add(a)
  conductor=w.get('continuous_conductor',w['id'])
  counts[a].add(conductor);counts[b].add(conductor)
 assert max(map(len,counts.values()))<=2
 for name in set(net.values()):
  nodes={ep for ep in active if net[ep]==name}
  if name=='NC':assert all(not graph[x] for x in nodes);continue
  todo=[next(iter(nodes))];seen=set()
  while todo:
   x=todo.pop()
   if x not in seen:seen.add(x);todo.extend(graph[x]-seen)
  assert seen==nodes,(name,nodes-seen)
print('PASS: independent endpoint coverage, package maps, coordinate uniqueness, NC isolation, H4 assignment, four pull-up populations and wire continuity.')
