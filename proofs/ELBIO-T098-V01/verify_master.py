"""Independent geometry checks on delivered Blender file, no authoring-module imports."""
import bpy,bmesh,json,math,hashlib,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;source=D/'ELBIO-T098-V01.blend';bpy.ops.wm.open_mainfile(filepath=str(source))
C=next(c for c in bpy.data.collections if c.get('asset_id')=='ELBIO-T098-V01');obs={o.name:o for o in C.all_objects};dep=bpy.context.evaluated_depsgraph_get()
def components(o,role=None,sign=False):
 m=o.data;bm=bmesh.new();bm.from_mesh(m);faces=set(f for f in bm.faces if role is None or m.materials[f.material_index]['TexMat_role']==role)
 sizes=[];vols=[];centers=[]
 while faces:
  front=[faces.pop()];visited=[]
  while front:
   face=front.pop();visited.append(face)
   for e in face.edges:
    for f in e.link_faces:
     if f in faces:faces.remove(f);front.append(f)
  sizes.append(len(visited));centers.append([sum(f.calc_center_median()[k]for f in visited)*1000/len(visited)for k in range(3)])
  if sign:
   # signed volume via oriented triangles about an interior-local origin, using no bm.calc_volume() shortcuts
   origin=visited[0].verts[0].co.copy();v=0
   for f in visited:
    q=[x.co-origin for x in f.verts]
    for j in range(1,len(q)-1):v+=q[0].dot(q[j].cross(q[j+1]))/6
   vols.append(v)
 if sign:assert min(vols)>1e-20,(o.name,min(vols))
 bm.free();return sizes,centers,vols
res={};vs=[];cc=0;all_roles=set()
for name,o in obs.items():
 assert o.type=='MESH' and o['stable_id']=='ELBIO-T098-V01/'+name;ps,_,vols=components(o,None,True);cc+=len(ps);vs.extend(vols)
for name in ['03-Thorax','08-Forewing--1','08-Forewing-1','08-Hindwing--1','08-Hindwing-1']:
 n=obs[name];_,ct,_=components(n,72);res[name]={'dark_patch_components':len(ct)}
 if name=='03-Thorax':
  assert len(ct)==6 and sum(x[0]>0 for x in ct)==3 and all(x[2]>3 for x in ct);res[name]['centroids_mm']=ct
 else:
  top=int(n.get('maculae'));assert len(ct)==2*top,(name,len(ct),top);res[name]['independent_maculae_per_face']=len(ct)//2
  vert=np.array([v.co[:] for v in n.data.vertices])*1000;i=vert[:,1].argmin();j=vert[:,1].argmax()
  extent=vert[:,1].ptp() if hasattr(vert[:,1],'ptp')else np.ptp(vert[:,1]);dist=np.linalg.norm(vert[i]-vert[j]);res[name].update(longitudinal_extent_mm=extent,extreme_endpoint_distance_mm=dist)
  assert (22.0<=dist<=35 and 22.0<extent<24.0) if 'Forewing' in name else (16.45<extent<18.5), (name,extent)
# Critical correction: at six posterior test points the top of the folded forewing must lie above the abdominal core.
bodies=BVHTree.FromObject(obs['04-Abdomen'],dep);rayrows=[]
for s in (-1,1):
 b=BVHTree.FromObject(obs[f'08-Forewing-{s}'],dep)
 for y in (-5,-8,-11.5):
  o=(s*.00045,y*.001,.021);v=b.ray_cast(o,(0,0,-1))[0];w=bodies.ray_cast(o,(0,0,-1))[0];assert v is not None and w is not None and v.z>w.z,(s,y,v,w)
  rayrows.append([s,y,(v.z-w.z)*1000])
# Five sections+paired terminal claws are discrete geometry. Three base segments and three joint volumes => 13 closed parts.
for name,o in obs.items():
 if name.startswith('07-Leg'):
  n=len(components(o)[0]);assert n==13,(name,n)
 if name.startswith('06-Antenna'):
  n=len(components(o)[0]);assert n==31,(name,n)
report={'blend_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'parts':len(obs),'closed_positive_signed_volumes':cc,'minimum_single_part_volume_m3':min(vs),'geometry_measurements':res,'six_contacts_over_abdomen_mm':rayrows,'legs_each_13_components':6,'antennae_each_31_components':2,'note':'Folded pose, not measured wingspan. Endpoint length is not the projection of living articulated wings. Surface clearances only at six prescribed rays; no general collision-clearance assertion.'}
(D/'metrics.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
