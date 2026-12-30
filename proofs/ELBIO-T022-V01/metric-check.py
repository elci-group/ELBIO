import json
from pathlib import Path
D=Path(__file__).resolve().parent
j=json.loads((D/'organ-manifest.json').read_text())
s=lambda v:[min(v),max(v)]
assert len(j['shoots'])==3 and j['root_to_shoot_connections']==3
assert j['leaflets']==2*len(j['paired_leaves'])==j['stipules']
assert j['tendrils']==len(j['paired_leaves'])
n=len(j['flowers']);assert n==sum(r['flowers'] for r in j['racemes'])
assert [j[k] for k in ['standard_petals','wing_petals','keel_petals','calyx_teeth']]==[n,2*n,2*n,5*n]
for rec in j['racemes']:assert 3<=rec['flowers']<=12 and 50<=rec['peduncle_mm']<=150
for rec in j['paired_leaves']:assert 12<=rec['leaf_mm']<=35 and 4<=rec['nominal_width_mm']<=10
for rec in j['flowers']:assert 12-0.1<=rec['corolla_length_mm']<=17
out={'shoot_rise_m':s([r['height_m'] for r in j['shoots']]),'leaflet_nominal_mm':s([r['leaf_mm'] for r in j['paired_leaves']]),'leaflet_width_nominal_mm':s([r['nominal_width_mm'] for r in j['paired_leaves']]),'flowers_per_raceme':s([r['flowers'] for r in j['racemes']]),'nominal_corolla_axis_mm':s([r['corolla_length_mm'] for r in j['flowers']]),'raceme_peduncle_mm':s([r['peduncle_mm'] for r in j['racemes']]),'note':'Checks authoring parameters against botanical ranges. Does not equate to independent biometric measurement or actual specimen.'}
(D/'metric-check.json').write_text(json.dumps(out,indent=2));print(out)
