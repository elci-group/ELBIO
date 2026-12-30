import json
from pathlib import Path
D=Path(__file__).resolve().parent
j=json.loads((D/'organ-manifest.json').read_text())
checks=[]
def gate(ok):checks.append(bool(ok));assert ok
for leaf in j['leaves']:
 gate(len(leaf['leaflet_lengths_mm'])==5)
 for L in leaf['leaflet_lengths_mm']:gate(8<=L<=22)
for u in j['umbels']:
 gate(5<=u['flowers']<=12);gate(u['peduncle_mm']<=160)
for f in j['flowers']:
 gate(10<=f['nominal_corolla_mm']<=13)
gate(j['hollow_stems']==len(j['shoots']))
gate(j['leaflets']==5*len(j['leaves'])+3*len(j['umbels']))
gate(j['calyx_teeth']==5*len(j['flowers']));gate(j['standard_petals']==len(j['flowers']));gate(j['wing_petals']==j['keel_petals']==2*len(j['flowers']))
print(len(checks),'nominal source-range and organ count checks pass')
(D/'metric-check.json').write_text(json.dumps({'passed':len(checks),'scope':'nominal authored organ parameters and counts, not surveyed specimen'},indent=2))
