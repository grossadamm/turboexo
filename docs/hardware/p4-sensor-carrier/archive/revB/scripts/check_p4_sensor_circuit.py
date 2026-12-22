#!/usr/bin/env python3
"""Structural checks and DC arithmetic, NOT a SPICE/hardware qualification."""
import json
import xml.etree.ElementTree as ET
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'docs/hardware/p4-sensor-carrier'
n=json.loads((p/'netlist.json').read_text());c=n['components']
assert n['revision']=='B'
expected={1:'HOST_5V',2:'HOST_5V',3:'GND',4:'GND',17:'DIG1',18:'DIG2',19:'REPLAY',20:'SPARE_BTN',21:'MODE',22:'BRIGHTNESS',23:'P4_TX',24:'P4_RX',25:'SDA',26:'SCL',28:'BRAKE'}
assert c['J1']['pins']=={str(i):expected.get(i,'NC') for i in range(1,31)}
assert c['J3']['pins']['2']=='NC'
assert not any(f'CC{i}' in c for i in range(4))
assert c['U2']['pins']['13']=='HOST_3V3'
assert c['U2']['pins']['4']==c['U2']['pins']['5']=='GND'
for i,(no,com,en) in enumerate([(3,2,1),(14,15,16),(11,10,9),(6,7,8)]):
 assert c['U2']['pins'][str(no)]==f'SENSE{i}'
 assert c['U2']['pins'][str(com)]==f'COM{i}'
 assert c['U2']['pins'][str(en)]=='HOST_3V3'
 assert c['U1']['pins'][f'A{i}']==f'ADC{i}'
 assert c[f'RA{i}']['pins']=={'1':f'RAW{i}','2':f'SENSE{i}'}
 assert c[f'DB{i}']['pins']=={'A':'HOST_3V3','K':f'FEED{i}'}
 assert c[f'DN{i}']['pins']=={'A':'GND','K':f'BIAS{i}'}
 assert c[f'UB{i}']['pins']=={'1':f'BIAS{i}','2':'GND','3':f'REF{i}'}
 for stem in ['DB','RF','UB','RR','DN','DZ','RE']:assert c[f'{stem}{i}']['fitted'] is (i==0)
for i,net in enumerate(['BRAKE','DIG1','DIG2']):
 assert c[f'UO{i}']['pins']=={'1':f'LED{i}','3':f'X{i}','4':'GND','6':net}
 assert c[f'DT{i}']['pins']=={'A':f'TERM{i}','K':f'SW{i}'}
 assert c[f'DG{i}']['pins']=={'A':'GND','K':f'X{i}'}
 assert c[f'DR{i}']['pins']=={'A':f'X{i}','K':f'LED{i}'}
 assert c[f'RP{i}']['pins']=={'1':'HOST_3V3','2':net}
ET.parse(p/'schematic.svg')
ratio=10000*1.001/(20000*.999+10000*1.001)
vfault=24*ratio
assert vfault<12-3.6
leakage_allowance=5e-6*(20000*10000/(20000+10000))
assert vfault+leakage_allowance<12-3.6
rp_top=24/(20000*.999+10000*.999)
p_top=rp_top**2*20000*1.001
assert p_top<.25
fuel_fault_power=(24+1.30)**2/990
assert fuel_fault_power<2
backup_current=(24-5.355)/990
assert backup_current<.020
assert 5.355/32670<.003
opto_negative_power=24**2/990
assert opto_negative_power<2
contact_margin=(4.75-.9-.9-1.45)-.001*(1330*1.01)
assert contact_margin>0
collector_load=(3.6-.4)/(13000*.99)
assert collector_load<.30*.001
checks={'structural':'PASS','fitted_components':sum(x['fitted'] is True for x in c.values()),'DNP_positions':sum(x['fitted'] is False for x in c.values()),'conditional_positions':sum(x['fitted']=='conditional' for x in c.values()),'MAX_source_abs_V_at_24V_fault':vfault,'negative_fault_margin_V_with_5uA_leakage':12-3.6-vfault-leakage_allowance,'divider_upper_resistor_W_conservative':p_top,'fuel_bias_resistor_W_at_negative24':fuel_fault_power,'backup_Zener_current_A_at_5_355V':backup_current,'opto_series_resistor_W_at_negative24':opto_negative_power,'opto_contact_series_allowance_ohm_at_1mA_25C':contact_margin/.001,'opto_collector_load_A_at_VCE0_4':collector_load,'limits':'DC arithmetic with documented assumptions; no guaranteed transient response, temperature/PCB/hardware qualification'}
(p/'checks.json').write_text(json.dumps(checks,indent=2)+'\n');print(json.dumps(checks,indent=2))
