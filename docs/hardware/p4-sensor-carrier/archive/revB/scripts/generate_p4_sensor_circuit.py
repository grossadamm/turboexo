#!/usr/bin/env python3
"""Rev B named-net design. Not a physical perfboard placement."""
import json
from pathlib import Path
from html import escape
OUT=Path(__file__).resolve().parents[1]/'docs/hardware/p4-sensor-carrier'
parts={}
def p(ref,value,pins,fit=True):parts[ref]={'value':value,'pins':pins,'fitted':fit}
def r(ref,value,a,b,fit=True):p(ref,value,{'1':a,'2':b},fit)
def d(ref,value,a,k,fit=True):p(ref,value,{'A':a,'K':k},fit)
h4={1:'HOST_5V',2:'HOST_5V',3:'GND',4:'GND',17:'DIG1',18:'DIG2',19:'REPLAY',20:'SPARE_BTN',21:'MODE',22:'BRIGHTNESS',23:'P4_TX',24:'P4_RX',25:'SDA',26:'SCL',28:'BRAKE'}
p('J1','H4 cable connection 2x15 male',{str(i):h4.get(i,'NC') for i in range(1,31)})
p('J5','HOST 3.3V supply from user FFC',{'1':'HOST_3V3','2':'GND'})
p('J6','UART 3.3V-side access ONLY',{'1':'P4_TX','2':'P4_RX','3':'GND'})
p('U1','ADS1115 breakout',dict(VDD='HOST_3V3',GND='GND',ADDR='GND',SDA='SDA',SCL='SCL',ALRT='NC',A0='ADC0',A1='ADC1',A2='ADC2',A3='ADC3'))
p('U2','MAX4712ESE+ SOIC16',{'1':'HOST_3V3','2':'COM0','3':'SENSE0','4':'GND','5':'GND','6':'SENSE3','7':'COM3','8':'HOST_3V3','9':'HOST_3V3','10':'COM2','11':'SENSE2','12':'NC','13':'HOST_3V3','14':'SENSE1','15':'COM1','16':'HOST_3V3'})
r('R_BLEED3','680R 0.25W','HOST_3V3','GND');r('R_BLEED5','10k 0.25W','HOST_5V','GND')
for ref,net,val in [('C_U1','HOST_3V3','100n'),('C_U2','HOST_3V3','100n'),('C_BULK','HOST_3V3','1u')]:r(ref,val,net,'GND')
r('R_SDA','4.7k','HOST_3V3','SDA','conditional');r('R_SCL','4.7k','HOST_3V3','SCL','conditional')
for i,(j,name) in enumerate([('J2','FUEL'),('J3','OIL_TEMP'),('J7','ANALOG_SPARE1'),('J8','ANALOG_SPARE2')]):
 p(j,name,{'1':f'RAW{i}','2':'NC' if i==1 else 'GND'})
 for ref,val,a,b in [(f'RA{i}','20.0k 0.1% 0.25W',f'RAW{i}',f'SENSE{i}'),(f'RB{i}','10.0k 0.1% 0.25W',f'SENSE{i}','GND'),(f'CA{i}','100n X7R 25V',f'SENSE{i}','GND'),(f'RC{i}','1.00k 1%',f'COM{i}',f'ADC{i}'),(f'RD{i}','1M 1%',f'ADC{i}','GND')]:r(ref,val,a,b)
 fit=i==0
 d(f'DB{i}','BAS116','HOST_3V3',f'FEED{i}',fit)
 r(f'RF{i}','100R 1% 0.5W',f'FEED{i}',f'BIAS{i}',fit)
 p(f'UB{i}','TLVH431AILPR TO92',{'1':f'BIAS{i}','2':'GND','3':f'REF{i}'},fit)
 r(f'RR{i}','33k 1%',f'BIAS{i}',f'REF{i}',fit)
 d(f'DN{i}','BAT54','GND',f'BIAS{i}',fit)
 d(f'DZ{i}','1N5231B','GND',f'BIAS{i}',fit)
 r(f'RE{i}','1.00k 1% 2W flameproof',f'BIAS{i}',f'RAW{i}',fit)
for i,(j,net) in enumerate([('J4','BRAKE'),('J9','DIG1'),('J10','DIG2')]):
 p(j,'dry contact ONLY',{'1':f'SW{i}','2':'GND'})
 d(f'DS{i}','BAS116','HOST_5V',f'WET{i}');r(f'RS{i}','330R 1% 0.5W',f'WET{i}',f'LED{i}')
 p(f'UO{i}','TLP383 GB rank SO6L',{'1':f'LED{i}','3':f'X{i}','4':'GND','6':net})
 d(f'DR{i}','BAS116',f'X{i}',f'LED{i}');d(f'DG{i}','BAT54','GND',f'X{i}')
 r(f'RT{i}','1.00k 1% 2W flameproof',f'X{i}',f'TERM{i}');d(f'DT{i}','BAS116',f'TERM{i}',f'SW{i}')
 r(f'RP{i}','13k 1%','HOST_3V3',net)
for i,(j,net) in enumerate([('J11','MODE'),('J12','SPARE_BTN'),('J13','BRIGHTNESS'),('J14','REPLAY')]):
 p(j,'local dash button, no vehicle voltage',{'1':f'BTN{i}','2':'GND'})
 r(f'RL{i}','10k 1%','HOST_3V3',net);r(f'RK{i}','1k 1%',net,f'BTN{i}')
data={'revision':'B','status':'electrical design; bench/physical release recorded in REVIEW.md','host_power':{'J5.1':'user FFC20 host3.3V','J5.2':'user FFC21 GND','J1.1/J1.2':'H4 externally supplied5V bus tap, never external feed'},'limits':{'analog_normal':'0..5V; A0 passive fuel with independent bias','vehicle_digital_normal':'isolated dry contact to return, not 12V logic','signal_fault_design_target':'one connector signal at a time +/-24V DC relative to intact return; bench qualification required','host_3v3':'3.135..3.465V nominal target','host_5v':'4.75..5.25V wetting design requirement'},'components':parts,'notes':['NC pins individually unconnected.','Only bias cell0 fitted; complete other bias cells DNP.','BAS116/BAT54 pin1=A,pin3=K,pin2=NC.','Oil pin2 NC, oil unplugged until ground/curve established.']}
OUT.mkdir(parents=True,exist_ok=True);(OUT/'netlist.json').write_text(json.dumps(data,indent=2)+'\n')
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1480" role="img" aria-label="Rev B circuit sheets">','<style>text{fill:var(--foreground,#13202a);font:17px Arial,sans-serif}.h{font-size:23px;font-weight:bold}.t{font-size:27px;font-weight:bold}.s{font-size:15px}.b{fill:var(--card,#f5f7f9);stroke:var(--border,#b5bec8)}</style>']
def t(x,y,text,cls=''):svg.append(f'<text x="{x}" y="{y}" class="{cls}">{escape(text)}</text>')
def section(y,h,title,lines):
 svg.append(f'<rect class="b" x="16" y="{y}" width="968" height="{h}" rx="8"/>');t(36,y+32,title,'h')
 for i,text in enumerate(lines):t(36,y+69+33*i,text)
t(20,38,'P4 sensor carrier · Rev B','t');t(20,66,'Named-net circuit sheets. Not a solder-side layout; bench qualification remains required.','s')
section(85,180,'Connections and power',[
'J1 ↔ H4: 25 SDA15 · 26 SCL16 · 28 BRAKE14 · 17 DIG1/GPIO27 · 18 DIG2/GPIO28',
'Buttons: 21 MODE19 · 20 SPARE26 · 22 BRIGHTNESS20 · 19 REPLAY21',
'J6: 1=P4_TX17 (H4/23), 2=P4_RX18 (H4/24), 3=GND. 3.3 V interface only.',
'J5: 1=host FFC20/3.3 V, 2=FFC21/GND. H4/1–2: 5 V tap; H4/3–4: GND.'])
section(280,260,'Four analog channels · n = 0 fuel / 1 oil / 2 spare / 3 spare',[
'RAWn ── RA 20k ── SENSEn ── U2 NO → COM ── RC 1k ── ADCn',
'SENSEn → RB 10k → GND; CA 100nF to GND. RA/RB: 0.1%, ≥0.25 W.',
'ADCn → RD 1M → GND. No ADC/COM filter capacitor. U1 A0–A3 = ADC0–ADC3.',
'U2 MAX4712: V+13 and IN pins 1/16/9/8 = HOST_3V3; V−4/GND5 = GND.',
'NO→COM pairs: A0 3→2 · A1 14→15 · A2 11→10 · A3 6→7. Pin12 NC.',
'J2/7/8: pin1 RAW, pin2 GND. J3 oil: pin1 RAW1, pin2 NC; leave oil unplugged.'])
section(555,225,'Fuel excitation · separate shunt rail',[
'HOST_3V3 → DB0 BAS116 (A→K) → RF0 100Ω/0.5W → BIAS0 ≈1.24 V',
'BIAS0 → RE0 1k/2W → RAW0. UB0 TLVH431A: 1=cathode/BIAS0, 2=GND.',
'BIAS0 → RR0 33k → UB0 pin3 REF. DN0 BAT54: A=GND, K=BIAS0.',
'No capacitor across UB0. Other complete bias cells DNP; oil still uncharacterized.',
'DZ0 1N5231B: A=GND, K=BIAS0, backup clamp. DB0 blocks positive backfeed.'])
section(795,280,'Vehicle dry-contact inputs · brake / digital spare 1 / spare 2',[
'HOST_5V → DS BAS116 (A→K) → RS 330Ω → opto LED pin1(A) → pin3(K) = X',
'X → RT 1k/2W → DT BAS116 (A→K) → SW terminal → external switch → GND',
'DG BAT54: A=GND, K=X. DR BAS116: A=X, K=LED pin1 (reverse LED diode).',
'TLP383 GB: emitter4=GND, collector6=GPIO; RP 13k pulls GPIO to HOST_3V3.',
'J4 BRAKE→GPIO14 · J9 DIG1→GPIO27 · J10 DIG2→GPIO28; pin2=GND.',
'Closure→LOW. +fault/open→HIGH; negative fault may read LOW. No wire-break detection.',
'No collector capacitor. Shared ground: optical coupling is not galvanic isolation.'])
section(1090,160,'Four local buttons · short wiring beside the display',[
'HOST_3V3 → RL 10k → GPIO → RK 1k → pin1 → button → pin2/GND',
'J11 mode/GPIO19 · J12 spare/GPIO26 · J13 brightness/GPIO20 · J14 replay/GPIO21',
'Closed ≈0.30 V. Configure pulls OFF and 50 ms debounce; no ±24 V rating.'])
section(1265,150,'Supply, I²C and design limits',[
'680Ω HOST_3V3 bleed; 10k HOST_5V bleed. 100nF at U1/U2, 1µF bulk; I²C 0x48.',
'SDA/SCL pulls: one effective pair, 2.2–4.7k to shared 3.3 V. Never to 5 V.',
'±24 V is a signal-pin DC design target, not a load-dump or ground-pin fault rating.'])
t(20,1450,'Exact nets, fit/DNP state, BOM, gain changes and acceptance: README.md / netlist.json.','s')
svg.append('</svg>');s='\n'.join(svg);(OUT/'schematic.svg').write_text(s+'\n')
(OUT/'schematic.html').write_text('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0}svg{width:100%;height:auto;display:block}</style></head><body>'+s+'</body></html>\n')
print(f'Generated Rev B ({len(parts)} positions including DNP).')
