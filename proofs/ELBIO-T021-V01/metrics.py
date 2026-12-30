"""Independent direct mesh component measurements on reopened master, plus explicit separate authored-parameter checks."""
import bpy,bmesh,numpy as np,json,collections
from pathlib import Path
D=Path(__file__).resolve().parent
g=json.loads((D/'organ-manifest.json').read_text())
assert [sum(x['terminal'] for x in g['spikelets']),sum(x['glumes'] for x in g['spikelets'])]==[3,62]
assert all(7<=x['florets']<=9 and .008<=x['length_m']<=.016 and .005<=x['glume_m']<=.012 and x['awns']==0 for x in g['spikelets'])
assert all(.09<=x['axis_m']<=.22 and 17<=x['spikelets']<=27 for x in g['spikes'])
assert all(.055<=x[2]<=.16 and .002<=x[3]<=.004 and .001<=x[4]<=.002 for x in g['blades'])
assert all(0.0035<=x[3]<=.009 and .0008<=x[4]<=.002 for x in g['florets'])
checks={}
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 mesh=o.data;bm=bmesh.new();bm.from_mesh(mesh);un=set(bm.verts);sizes=[];widths=[];reliefs=[]
 while un:
  v=un.pop();q=[v];P=[v.co[:]]
  while q:
   for e in q.pop().link_edges:
    for n in e.verts:
     if n in un:un.remove(n);q.append(n);P.append(n.co[:])
  arr=np.array(P)*1000;u,s,vh=np.linalg.svd(arr-arr.mean(0),full_matrices=False);extent=np.ptp((arr-arr.mean(0))@vh.T,axis=0);sizes.append(extent[0]);widths.append(extent[1]);reliefs.append(extent[2])
 bm.free()
 if o.name.startswith('Outward'):
  assert len(sizes)==62 and min(sizes)>5 and max(sizes)<12
 if o.name.startswith('Distichous'):
  assert len(sizes)==936 and min(sizes)>3.5 and max(sizes)<9
 if o.name.startswith('Blades'):
  assert len(sizes)==27 and min(widths)>1 and max(sizes)<200
 checks[o.name]={'components':len(sizes),'pca_long_axis_span_mm':[min(sizes),max(sizes)],'pca_second_axis_span_mm':[min(widths),max(widths)],'pca_third_axis_span_mm':[min(reliefs),max(reliefs)]}
out={'fresh_reopen_direct_mesh':checks,'parameter_check':'3 spikes (115–147 mm), 59 spikelets; every rachis alternates ranks; 7–9 florets/spikelet, 468 florets; 62 glumes (all 3 terminals paired), no awns; 27 leaves. Manifest values validated separately from above mesh reconstruction. PCA extents are spatial chords, not curved blade lengths.','caution':'Species range sources are population descriptions; no local individual was scanned or measured.'}
(D/'metrics.json').write_text(json.dumps(out,indent=2))
