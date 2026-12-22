#!/usr/bin/env python3
"""Independent emitted-route audit; does not call the layout generator."""
import json
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from math import hypot
ROOT=Path(__file__).resolve().parents[1]/'docs/hardware/p4-sensor-carrier'
src=json.loads((ROOT/'electrical-definition.json').read_text())
d=json.loads((ROOT/'build/placement.json').read_text())
assert d['revision'] == 'E2'
assert d['electrical_revision'] == src['revision']
expected_u1 = {f'U1.{name}': [26, row] for row, name in enumerate(
 ('VDD','GND','SCL','SDA','ADDR','ALRT','A0','A1','A2','A3'), 2)}
expected_p1 = {f'P1.{name}': [29, row] for row, name in enumerate(
 ('3V3','GND','SDA','SCL','NC','MODE','SPARE'), 12)}
assert all(d['pads'][name] == xy for name, xy in (expected_u1 | expected_p1).items())
box = d['boxes']['P1']
assert all(abs(a-b)<1e-9 for a,b in zip(box, [29-1.5/2.54, 11.5, 29+1.5/2.54, 18.5]))
assert all(d['pins'][name]['connection_form'] == 'header_pin' for name in expected_p1)
tails=[r['tail'] for r in d['routes'] if r['tail']]
assert len(tails)==len(set(tails))
assert d['components']==src['components']
assert d['host_connection']==src['host_connection']
assert d['external_ground_plan']==src['external_ground_plan']
pads={k:tuple(v) for k,v in d['pads'].items()};supports={k:tuple(v) for k,v in d['reserved_joins'].items()}
allpoints=pads|supports
assert len(allpoints)==len(set(allpoints.values()))
assert all(1<=x<=30 and 1<=y<=22 for x,y in allpoints.values())
def gap(p,a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];q=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
 return hypot(p[0]-a[0]-q*dx,p[1]-a[1]-q*dy)*2.54
for oil,r9,r10 in product([True],[True],[True]):
 state={'base':True,'oil_bias':oil,'R9':r9,'R10':r10}
 def fit(ref,c):return c['fitted'] is True or (oil if ref in ['R8','D3'] else state.get(ref,False))
 active={f'{ref}.{pin}':net for ref,c in src['components'].items() if fit(ref,c) for pin,net in c['pins'].items()}
 parent={xy:xy for xy in product(range(1,31),range(1,23))}
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def union(a,b):parent[find(a)]=find(b)
 counts=Counter()
 for route in d['routes']:
  if not state[route['fit']]:continue
  counts[route['type']]+=1
  path=[tuple(p) for p in route['polyline']]
  contacts=[]
  for j in route['solder_points']:
   ep=j['terminal'];xy=tuple(j['pad']);assert xy==allpoints[ep]
   assert min(gap(xy,a,b) for a,b in zip(path,path[1:]))<1e-6
   if ep in active:assert active[ep]==route['net']!='NC'
   contacts.append(xy)
  if route['type']!='insulated':
   for xy in parent:
    if min(gap(xy,a,b) for a,b in zip(path,path[1:]))<=1.1+.325:
     contacts.append(xy)
  if route['type']=='lead_bridge':
   assert len(path)==2 and hypot(path[0][0]-path[1][0],path[0][1]-path[1][1])<=2**.5+1e-9
  for pt in contacts[1:]:union(contacts[0],pt)
 expected=defaultdict(set);actual=defaultdict(set)
 for ep,net in active.items():
  expected[ep if net=='NC' else net].add(ep);actual[find(pads[ep])].add(ep)
 assert {frozenset(g) for g in expected.values()}=={frozenset(g) for g in actual.values()},state
 assert find(pads['J4.2'])==find(pads['R15.1'])!=find(pads['P1.GND'])
 assert find(pads['R15.2'])==find(pads['P1.GND'])
 for ep in ['J2.2','J3.2','P1.NC','U1.ALRT','U1.A3']:assert actual[find(pads[ep])]=={ep}
 assert counts=={'rail':3,'lead_bridge':21,'insulated':12}
print('PASS: independent electrical equivalence with D3/R8 and R9/R10 installed, including intermediate bare-rail copper; one lead per hole, adjacent joins, NCs, brake return and host mapping.')
