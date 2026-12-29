import bpy,math,json,collections,sys,numpy as np
from pathlib import Path
from mathutils import Vector,Euler
P=Path(__file__).parent;D=P.parent/'v4-data'
leaf=next(o for o in bpy.context.scene.objects if 'lamina point instances' in o.name)
stem=next(o for o in bpy.context.scene.objects if 'attachment petioles' in o.name)
wood=next(o for o in bpy.context.scene.objects if 'swept wood paths' in o.name)
N=319920
assert len(leaf.data.vertices)==len(stem.data.vertices)==N
def attrs(o,n,k):
 a=o.data.attributes[n];out=np.empty(len(a.data)*(3 if k=='vector'else 1),np.float32 if k=='vector'else np.int32);a.data.foreach_get(k,out);return out.reshape(-1,3)if k=='vector'else out
def pos(o):
 q=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',q);return q.reshape(-1,3)
a=np.array([list(map(int,l.split()[1:]))for l in (D/'stage45.txt').open()if l.startswith('L ')],dtype=np.int64)
assert a.shape[0]==N and len(set(a[:,0]))==N
for o in [leaf,stem]:
 ids=(np.int64(45324)<<32)|(attrs(o,'branch_id','value').astype(np.int64)<<16)|attrs(o,'leaf_slot','value').astype(np.int64)
 assert np.array_equal(ids,a[:,0])
 assert np.isfinite(attrs(o,'leaf_rotation','vector')).all()and np.isfinite(attrs(o,'leaf_scale','vector')).all()
assert np.array_equal(pos(leaf),np.asarray(a[:,4:7]*1e-6,dtype=np.float32))
assert np.array_equal(pos(stem),np.asarray(a[:,1:4]*1e-6,dtype=np.float32))
lr=attrs(leaf,'leaf_rotation','vector');ls=attrs(leaf,'leaf_scale','vector');sr=attrs(stem,'leaf_rotation','vector');ss=attrs(stem,'leaf_scale','vector')
assert np.allclose(ls[:,0],a[:,7]*.001,rtol=0,atol=5e-9)
# Exact actual point carrier endpoint audit, every stalk transform: base + rotated unit Y scaled length.
mx=0.
for i in range(N):
 p=Vector(pos(stem)[i]) if False else Vector(a[i,1:4]*1e-6)
 q=p+Euler(sr[i].tolist(),'XYZ').to_quaternion()@Vector((0,float(ss[i,1]),0))
 d=(q-Vector(a[i,4:7]*1e-6)).length;mx=max(mx,d)
assert mx<.00025
me=wood.data;me.calc_loop_triangles()
assert len(me.vertices)==441464 and len(me.loop_triangles)==739932
assert len(me.materials)==1 and me.materials[0]['texmat_role'].startswith('bark.black_poplar')
assert all(math.isfinite(x)for l in me.uv_layers.active.data for x in l.uv)
# Actual connected-sweep edges manifold locally; welded branch union is not claimed.
co=collections.Counter(tuple(sorted((i,j))) for p in me.polygons for i,j in zip(p.vertices,list(p.vertices)[1:]+list(p.vertices)[:1]))
assert all(n==2 for n in co.values())
# Blender actual evaluated dependency-graph instances.
dg=bpy.context.evaluated_depsgraph_get();inst=collections.Counter()
# choose one mature secondary shoot and its primary shoot for a bounded native geometry check.
branch=(int(a[0,0])>>16)&65535;all_br=(a[:,0]>>16)&65535;slots=a[:,0]&65535
branch=int(np.unique(all_br[slots>80])[len(np.unique(all_br[slots>80]))//2])
groups=(slots-1)//10;target_group=63;parent_group=(target_group-48)//5
mask=(all_br==branch)&((groups==target_group)|(groups==parent_group))
ids=a[mask,0];pp=pos(leaf)[mask];sp=pos(stem)[mask]
def key(v):return tuple(round(float(x),5)for x in v)
want={'P. nigra leaf blade • metric scale parameter':set(key(v)for v in pp),'Poplar flattened petiole • normalized geometry':set(key(v)for v in sp)}
captured={k:[]for k in want}

for i in dg.object_instances:
 if i.is_instance:
  o=i.object
  if o:
   name=o.original.name;inst[name]+=1
   if name in want:
    if key(i.matrix_world.translation)in want[name]:captured[name].append(i.matrix_world.copy())

proof={'actual_point_carriers_each':N,'two_exact_canonical_ID_streams':True,'all_woody_and_blade_point_coordinates_float32_exact':True,'all_petiole_endpoints_max_m':mx,'wood_vertices':len(me.vertices),'wood_triangles':len(me.loop_triangles),'wood_edge_nonmanifold_local':sum(n!=2 for n in co.values()),'wood_metric_uv_finite':True,'actual_depsgraph_instances_by_object':dict(inst)}
print(json.dumps(proof,indent=2))
(P/'reopen-proof.json').write_text(json.dumps(proof,indent=2))
assert all(len(captured[k])==len(ids)for k in captured),(branch,target_group,len(ids),{k:len(v)for k,v in captured.items()})
# actual exact evaluated instance matrices from depsgraph and actual woody mesh components.
# Source-compatible generic native bank: leaves page79, bark76, petiole wood78; NOT a species-calibrated optical bake.
import struct
center=Vector(np.mean(pp,axis=0).tolist());records=[]
def rgb(m):
 def s(x):return max(0,min(255,round((12.92*x if x<.0031308 else 1.055*x**(1/2.4)-.055)*255)))
 return tuple(s(x)for x in m.diffuse_color[:3])
def emit(mesh,mat,uv,t,matrix,force_page=None):
 v=[matrix@mesh.vertices[j].co-center for j in t.vertices];normal=(v[1]-v[0]).cross(v[2]-v[0])
 if normal.length_squared<1e-15:return
 page=force_page if force_page else (79 if mat['texmat_role'].endswith('lamina') else 78)
 xy=[tuple(uv.data[k].uv)for k in t.loops]
 # Use actual physical metric positions projected to dominant axis as provisional UV for generic pages.
 ax=max(range(3),key=lambda i:abs(normal[i]));x,y=[i for i in range(3)if i!=ax];xy=[(p[x],p[y])for p in v]
 val=[]
 for p,(u,w)in zip(v,xy):val.extend((p.x,p.z,-p.y,u,w))
 records.append(struct.pack('<BBBB15f',page,*rgb(mat),*val))
for name,matrices in captured.items():
 donor=bpy.data.objects[name];mesh=donor.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active
 for matrix in matrices:
  for t in mesh.loop_triangles:emit(mesh,mesh.materials[t.material_index],uv,t,matrix)
branch_attr=attrs(wood,'branch_id','value');group_attr=attrs(wood,'twig_group','value')
start=len(records)
for t in me.loop_triangles:
 if all(branch_attr[j]==branch and group_attr[j] in [target_group,parent_group] for j in t.vertices):emit(me,me.materials[t.material_index],me.uv_layers.active,t,wood.matrix_world,76)
with open(P/'native-detail.tri','wb')as f:f.write(struct.pack('<8sI',b'WLTRI01\0',len(records))+b''.join(records))
(P/'native-detail-proof.json').write_text(json.dumps({'actual_depsgraph_transforms_per_part':{k:len(v)for k,v in captured.items()},'selected_branch':branch,'selected_shoot_groups':[parent_group,target_group],'selected_canonical_leaf_ids':[int(i)for i in ids],'native_records':len(records),'wood_records':len(records)-start,'model_center_m':list(center),'native_scope':'actual narrow subset using original generic park pages and physical metric projection; not species optical calibration or whole tree native runtime'},indent=2))

