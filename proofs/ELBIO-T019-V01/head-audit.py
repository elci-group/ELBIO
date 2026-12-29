import bpy,json,numpy as np
from pathlib import Path
D=Path('/tmp/elbio-wave23-yorkshire-fog')
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T019-V01.blend'))
r=bpy.data.collections['ELBIO-T019-V01 | flowering Yorkshire fog'];o=next(o for o in r.all_objects if o.name.startswith('Ovoid branched'))
p=np.array([tuple(o.matrix_world@v.co)for v in o.data.vertices],np.float64)
heads=json.load(open(D/'organ-manifest.json'))['heads']
ds=[];params=[]
for h in heads:
 a=np.array(h['base']);b=np.array(h['tip']);d=(b-a)/np.linalg.norm(b-a)
 t=(p-a)@d
 pp=p-a-np.clip(t,0,np.linalg.norm(b-a))[:,None]*d
 ds.append(np.linalg.norm(pp,axis=1));params.append((a,d,t))
dmat=np.vstack(ds);assignment=dmat.argmin(axis=0);sort=np.sort(dmat,axis=0);margin=sort[1]-sort[0]
out=[]
for k,h in enumerate(heads):
 a,d,t=params[k];sel=assignment==k;q=p[sel];assert q.shape[0]>1000
 tt=t[sel];xy=q-a-tt[:,None]*d
 # Maximum span of perpendicular projection, measured over 180 directions, not exact phyto survey.
 u=np.cross(d,[0,0,1]);u/=np.linalg.norm(u);v=np.cross(d,u)
 mn=float(tt.min());mx=float(tt.max());width=max(float(np.ptp(xy@((u*np.cos(a)+v*np.sin(a)))))for a in np.linspace(0,np.pi,180))
 assert .04<=mx-mn<=.18 and .015<=width<=.07,(h['id'],mx-mn,width)
 out.append(dict(id=h['id'],fresh_vertices=int(sel.sum()),axis_extent_m=mx-mn,projected_max_width_m=width,nearest_axis_min_gap_m=float(margin[sel].min()),scope='nearest authored head-axis assignment of disjoint panicle mesh; local axis projected extents'))
json.dump(out,open(D/'head-audit.json','w'),indent=2);print('fresh native head extents',out)
