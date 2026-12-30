import bpy,numpy as np,json,bmesh,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T018-V01.blend'))
manifest=json.load(open(D/'organ-manifest.json')); checks=[]
def check(n,x,lo,hi):
 assert lo<=x<=hi,(n,x,lo,hi);checks.append((n,x,lo,hi))
for t in manifest['tillers']:
 if t['fertile']:check('culm_m',t['culm_m'],.10,.45)
for l in manifest['blades']:check('blade_path_m',l['path_m'],.02,.25);check('nominal_folded_width_m',l['max_width_m'],.0003,.0007)
for s in manifest['sheaths']:check('sheath_m',s['length_m'],.01,.10);check('ligule_m',s['ligule_m'],.00025,.00025)
for p in manifest['panicles']:check('panicle_axis_m',p['axis_m'],.01,.20);check('nodes',p['nodes'],6,13);check('spikelet_count',len(p['spikelet_ids']),3,30)
for s in manifest['spikelets']:check('spikelet_m',s['length_m'],.005,.013);check('florets_per_spikelet',s['florets'],3,6);check('lower_glume_m',s['lower_glume_m'],.0025,.0035);check('upper_glume_m',s['upper_glume_m'],.003,.0055)
for f in manifest['florets']:check('lemma_m',f['lemma_m'],.0035,.005);check('awn_m',f['awn_m'],.0005,.0025)
# Actual independently measured leaf ring widths and centerline lengths from reopened Blender; each leaf constructed sequentially as 21x11 ring verts.
leaf=bpy.data.objects['Filiform folded and grooved blade sections'];arr=np.array([tuple(v.co) for v in leaf.data.vertices],np.float64).reshape((-1,21,11,3))
width=np.max(np.linalg.norm(arr[:,:,0]-arr[:,:,5],axis=2),axis=1)
path=np.sum(np.linalg.norm(np.diff(arr.mean(axis=2),axis=1),axis=-1),axis=1)
for w,L in zip(width,path):check('reopened_max_w_m',float(w),.0003,.0007);check('reopened_arc_m',float(L),.02,.25)
bm=bmesh.new();bm.from_mesh(bpy.data.objects['Tubular red basal sheaths and low ligules'].data)
todo=set(bm.verts);g=[]
while todo:
 v=todo.pop();stack=[v];comp=[v]
 while stack:
  v=stack.pop()
  for ed in v.link_edges:
   u=ed.other_vert(v)
   if u in todo:todo.remove(u);stack.append(u);comp.append(u)
 e={ed for v in comp for ed in v.link_edges};f={fa for v in comp for fa in v.link_faces};chi=len(comp)-len(e)+len(f);g.append(chi)
assert g.count(0)==101 and g.count(2)==101
bm.free()
summary={}
for n,x,lo,hi in checks:
 s=summary.setdefault(n,{'count':0,'min':x,'max':x,'lower':lo,'upper':hi});s['count']+=1;s['min']=min(s['min'],x);s['max']=max(s['max'],x)
result={'checks':len(checks),'ranges':summary,'fresh_tubular_sheaths_genus1':g.count(0),'fresh_membranous_ligules_genus0':g.count(2),'scope':'Actual reopened blade geometry and sheath topology; other organ values authored centerline metrics, NOT claimed as measured ranges from photographs. No microscopically measured optical thickness.'}
(D/'metrics.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
