#!/usr/bin/env python3
"""Generate Rev A's named-net circuit and SVG; not a perfboard placement."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/hardware/p4-sensor-carrier'
OUT.mkdir(parents=True, exist_ok=True)
parts = {}

def part(ref, value, pins, fitted=True):
    parts[ref] = dict(value=value, pins=pins, fitted=fitted)

part('J1', 'H4 mating female 2x15', {str(i): {3:'GND',4:'GND',19:'REPLAY',21:'MODE',22:'BRIGHTNESS',23:'P4_TX',24:'P4_RX',25:'SDA',26:'SCL',28:'BRAKE_IN'}.get(i,'NC') for i in range(1,31)})
part('J6', '2x3 access header, 3.3V logic only', {'1':'P4_TX','2':'P4_RX','3':'MODE','4':'BRIGHTNESS','5':'REPLAY','6':'GND'})
part('J5', 'Host FFC power breakout lead', {'1':'HOST_3V3','2':'GND'})
part('U1', 'ADS1115 breakout, label-based pins', dict(VDD='HOST_3V3', GND='GND', SDA='SDA', SCL='SCL', ADDR='GND', ALRT='NC', A0='FUEL_ADC', A1='OIL_ADC', A2='GND', A3='GND'))
for ref, signal in [('J2','FUEL'),('J3','OIL'),('J4','BRAKE_SW')]:
    part(ref, '2-pin sensor connector', {'1':signal, '2':'NC' if ref=='J3' else 'GND'})
for ref,value,a,b,fitted in [
    ('R1','1k','HOST_3V3','FUEL',True),('R2','1k','FUEL','FUEL_ADC',True),
    ('R3','TBD oil bias','HOST_3V3','OIL',False),('R4','1k','OIL','OIL_ADC',True),
    ('R5','10k','HOST_3V3','BRAKE_IN',True),('R6','1k','BRAKE_IN','BRAKE_SW',True),
    ('R7','4.7k','HOST_3V3','SDA','conditional'),('R8','4.7k','HOST_3V3','SCL','conditional')]:
    part(ref,value,{'1':a,'2':b},fitted)
for ref,value,net in [('C1','100n','HOST_3V3'),('C2','1u','HOST_3V3'),('C3','100n','FUEL_ADC'),('C4','100n','OIL_ADC'),('C5','100n','BRAKE_IN')]:
    part(ref,value,{'1':net,'2':'GND'})
data = dict(revision='A1', date='2026-11-19', status='HOLD: bench-only; no vehicle connection or solder release',
            host_power={'J5.1':'4D user FFC pin 20 (3.3V)', 'J5.2':'4D user FFC pin 21 (GND)'},
            components=parts, notes=['NC endpoints are individually unconnected, not a shared net.',
            'J1 pin N mates to H4 pin N; not a solder-side physical view.',
            'R3 not fitted; J3 unplugged and oil channel disabled; J3.2 NC, no added engine ground wire.',
            'R7/R8 fit only if breakout does not already provide suitable pull-ups.'])
(OUT/'netlist.json').write_text(json.dumps(data,indent=2)+'\n')

s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 1230" role="img" aria-label="P4 sensor carrier Rev A electrical schematic">',
'''<style>svg{background:var(--background,#fff);color:var(--foreground,#152330)}text{fill:currentColor;font-family:Arial,sans-serif;font-size:17px}.title{font-size:26px;font-weight:bold}.head{font-size:21px;font-weight:bold}.small{font-size:15px}.wire{stroke:currentColor;stroke-width:2;fill:none}.box{fill:var(--card,#f6f8fa);stroke:var(--border,#b4bdc8);stroke-width:1.5}.res{fill:var(--background,#fff);stroke:currentColor;stroke-width:2}.dot{fill:currentColor}</style>''']
def txt(x,y,t,cls=''):
    s.append(f'<text x="{x}" y="{y}" class="{cls}">{escape(t)}</text>')
def line(x1,y1,x2,y2):
    s.append(f'<path class="wire" d="M{x1} {y1} L{x2} {y2}"/>')
def dot(x,y): s.append(f'<circle class="dot" cx="{x}" cy="{y}" r="4"/>')
def box(x,y,w,h): s.append(f'<rect class="box" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')
def resistor(x,y,label):
    line(x,y,x+15,y)
    s.append(f'<rect class="res" x="{x+15}" y="{y-9}" width="64" height="18"/>')
    line(x+79,y,x+95,y)
    txt(x+8,y-19,label)
def cap(x,y,label):
    line(x,y,x,y+23);line(x-13,y+23,x+13,y+23);line(x-13,y+31,x+13,y+31);line(x,y+31,x,y+57)
    line(x-13,y+57,x+13,y+57);line(x-8,y+63,x+8,y+63);line(x-3,y+69,x+3,y+69)
    txt(x+20,y+35,label)

txt(20,38,'ESP32-P4 sensor carrier · Rev A1','title')
txt(20,65,'HOLD: bench-only draft. No vehicle hookup or solder release. See REVIEW.md.','small')
box(20,85,900,226)
txt(40,115,'Host connection and ADC','head')
txt(40,147,'J1 female socket → P4 H4')
for y,t in [(176,'25: SDA → GPIO15   |   26: SCL → GPIO16'),(202,'28: BRAKE_IN → GPIO14   |   3, 4: GND'),(228,'J6 pins 1–6: P4_TX, P4_RX, MODE,'),(254,'BRIGHTNESS, REPLAY, GND (3.3 V logic)'),(281,'J6 maps H4: 23, 24, 21, 22, 19, 3/4')]: txt(40,y,t,'small')
txt(470,147,'U1 ADS1115 breakout (use printed pin labels)')
for y,t in [(176,'VDD: HOST_3V3   |   GND, ADDR: GND'),(202,'SDA: SDA   |   SCL: SCL   |   ALRT: NC'),(228,'A0: FUEL_ADC   |   A1: OIL_ADC'),(254,'A2, A3: GND'),(281,'Address 0x48 · single-shot · ±4.096 V · 128 SPS')]: txt(470,y,t,'small')

box(20,326,900,180)
txt(40,356,'Shared 3.3 V supply and I²C pull-ups','head')
txt(40,386,'Host user FFC/20 → J5/1 → HOST_3V3')
txt(40,412,'Host user FFC/21 → J5/2 → GND')
txt(40,442,'C1 100 nF + C2 1 µF: HOST_3V3 to GND')
txt(40,477,'No independent supply. H4’s 5 V pins are unused.','small')
txt(540,386,'HOST_3V3');line(640,395,640,416)
line(640,416,680,416);resistor(680,416,'R7 4.7k');line(775,416,820,416);txt(830,422,'SDA')
line(640,416,640,463);line(640,463,680,463);resistor(680,463,'R8 4.7k');line(775,463,820,463);txt(830,469,'SCL')
txt(540,495,'R7/R8 only if needed; inspect breakout pulls.','small')

def analog(y,title,bias,series,capref,node,adc,connector,note):
    box(20,y,900,216);txt(40,y+30,title,'head')
    txt(40,y+82,'HOST_3V3');line(155,y+76,190,y+76);resistor(190,y+76,bias)
    line(285,y+76,370,y+76);dot(370,y+76);txt(330,y+58,node)
    line(370,y+76,490,y+76);resistor(490,y+76,series);line(585,y+76,690,y+76);dot(690,y+76)
    line(690,y+76,775,y+76);txt(785,y+82,adc)
    cap(690,y+76,capref+' 100n')
    line(370,y+76,370,y+122)
    s.append(f'<circle class="res" cx="370" cy="{y+126}" r="4"/>')
    txt(385,y+132,connector+'/1')
    txt(40,y+149,connector+'/1: signal ← '+node)
    txt(40,y+175,connector+'/2: '+('NC — no engine-ground wire' if connector=='J3' else 'GND → dedicated sender return'))
    txt(40,y+201,note,'small')
analog(521,'Fuel level · original sender, old gauge disconnected','R1 1k','R2 1k','C3','FUEL','A0','J2','Sender connects J2/1 to J2/2. Calibrate actual fuel quantities; 1k bias is retained.')
analog(752,'Oil temperature · Dweekiy single-stud sender','R3 EMPTY','R4 1k','C4','OIL','A1','J3','R3 socket empty; J3 unplugged until characterized. Sender return is its metal body.')

box(20,983,900,204);txt(40,1014,'Brake-fluid reservoir switch · isolated dry contact','head')
txt(40,1068,'HOST_3V3');line(155,1062,190,1062);resistor(190,1062,'R5 10k')
line(285,1062,400,1062);dot(400,1062);txt(325,1042,'BRAKE_IN')
line(400,1062,510,1062);resistor(510,1062,'R6 1k');line(605,1062,720,1062);txt(730,1068,'J4/1: switch')
cap(400,1062,'C5 100n');line(400,1062,400,1080)
txt(40,1110,'BRAKE_IN → H4/28 (GPIO14)')
txt(40,1136,'Closed: 0.30 V = low fluid')
txt(40,1162,'Open: 3.3 V; broken wire also reads open','small')
txt(640,1110,'Switch other contact → J4/2 GND','small')
txt(640,1136,'GPIO internal pulls OFF','small')
txt(640,1162,'Firmware debounce: 50 ms','small')
txt(20,1215,'RC filtering only; no 12 V input tolerance. Mechanical layout and powered tests remain open.','small')
s.append('</svg>')
svg='\n'.join(s)
(OUT/'schematic.svg').write_text(svg+'\n')
(OUT/'schematic.html').write_text('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0}svg{display:block;width:100%;height:auto}</style></head><body>'+svg+'</body></html>\n')
print('Generated netlist.json, schematic.svg, schematic.html')
