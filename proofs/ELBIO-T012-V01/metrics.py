import bpy,json,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T012-V01.blend'))
m=json.load(open(D/'organ-manifest.json'))
leaf=bpy.data.objects['02 Serrate compound leaflets'];a=np.array([v.co[:] for v in leaf.data.vertices],float);assert len(a)==666*len(m['leaves'])
lengths=[];widths=[];terminal=[];checks=0
for i,r in enumerate(m['leaves']):
 p=a[i*666:(i+1)*666];d=np.array(r['direction']);s=np.cross(d,[0,0,1]);s/=np.linalg.norm(s);L=float(np.ptp(p@d));W=float(np.ptp(p@s));assert abs(L-r['length_m'])<3e-6;assert W<=r['width_m']+.000001 and W>=r['width_m']*.75
 lengths.append(L);widths.append(W);checks+=3
 if r['terminal']:assert .03<=L<=.16 and .015<=W<=.15;terminal.append((L,W));checks+=2
fruit=bpy.data.objects['06 Individual aggregate drupelets'];a=np.array([v.co[:] for v in fruit.data.vertices],float)
# Each 8×6 ellipsoid consists of 2 + 5*8 vertices, 40 fruit bodies per receptacle.
assert len(a)==42*sum(x['drupelets'] for x in m['fruits'])
fl=[];fw=[];ofs=0
for r in m['fruits']:
 p=a[ofs:ofs+42*r['drupelets']];ofs+=len(p);d=np.array(r['axis']);u=np.cross(d,[0,0,1]);u/=np.linalg.norm(u);v=np.cross(d,u);L=float(np.ptp(p@d));W=max(float(np.ptp(p@u)),float(np.ptp(p@v)));assert .00995<=W<=.030 and .010<=L<=.024,(r['id'],W,L)
 checks+=3;fl.append(L);fw.append(W)
assert ofs==len(a)
q={'fresh_mesh_measurements':checks,'leaflets':len(lengths),'terminal_leaflets':len(terminal),'terminal_projected_length_mm':[min(t[0] for t in terminal)*1000,max(t[0] for t in terminal)*1000],'terminal_projected_width_mm':[min(t[1] for t in terminal)*1000,max(t[1] for t in terminal)*1000],'all_leaflets_projected_length_mm':[min(lengths)*1000,max(lengths)*1000],'all_leaflets_projected_width_mm':[min(widths)*1000,max(widths)*1000],'fruit_aggregate_count':len(fl),'fruit_projected_length_mm':[min(fl)*1000,max(fl)*1000],'fruit_projected_width_mm':[min(fw)*1000,max(fw)*1000],'separate_drupelets':sum(x['drupelets'] for x in m['fruits']),'compound_leaf_groups':len(set(x['group'] for x in m['leaves'])),'prickles':m['prickles'],'within_rounding_0.05mm':sum(w<.010 for w in fw),'scope':'Aggregate profile comparison; fruit outer tip extensions differ from nominal receptor axis; not taxonomic key or measured anatomy.'}
json.dump(q,open(D/'metrics.json','w'),indent=2);print(json.dumps(q,indent=2))
