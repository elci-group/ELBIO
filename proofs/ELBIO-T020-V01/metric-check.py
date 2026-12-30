import json
from pathlib import Path
p=Path(__file__).parent
j=json.loads((p/'organ-manifest.json').read_text());N=0
def ck(v):
 global N
 assert v;N+=1
for s in j['shoots']:ck(60<=s['culm_height_mm']<=600);ck(3<=s['nodes']<=5)
for l in j['leaves']:ck(0<l['length_mm']<=200);ck(2<=l['width_mm']<=8)
expected=0
for s in j['spikes']:
 ck(20<=s['length_mm']<=120)
 ck(s['triplets']==s['rachis_nodes'])
 expected+=s['triplets']*3
 for k in range(s['triplets']):
  ck(sorted(x['position'] for x in j['spikelets'] if x['shoot']==s['shoot'] and x['node']==k)==[-1,0,1])
ck(len(j['spikelets'])==expected)
for x in j['spikelets']:
 ck(7<=x['lemma_mm']<=11)
 ck((15<=x['lemma_awn_mm']<=45) if x['position']==0 else (8.5<=x['lemma_awn_mm']<=40))
 ck(x['glume_count']==2)
ck(j['awn_count']==expected*3)
receipt=dict(passed=N,spikelets=expected,leaves=len(j['leaves']),culms=len(j['shoots']),spikes=len(j['spikes']),awns=j['awn_count'],scope='Nominal parameter ranges and counts only; no field specimen measurement.')
print(json.dumps(receipt));(p/'metric-check.json').write_text(json.dumps(receipt,indent=2)+'\n')
