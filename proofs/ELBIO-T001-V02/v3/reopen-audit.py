import bpy,math,json,collections,sys,numpy as np
from pathlib import Path
from mathutils import Vector,Euler
P=Path(__file__).parent;D=P.parent/'v3-data'
leaf=next(o for o in bpy.context.scene.objects if 'lamina point instances' in o.name)
stem=next(o for o in bpy.context.scene.objects if 'attachment petioles' in o.name)
wood=next(o for o in bpy.context.scene.objects if 'swept wood paths' in o.name)
N=175784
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
print("endpoint max",mx,flush=True);assert mx<.00025
me=wood.data;me.calc_loop_triangles()
assert len(me.vertices)==249248 and len(me.loop_triangles)==419572
assert len(me.materials)==1 and me.materials[0]['texmat_role'].startswith('bark.black_poplar')
assert all(math.isfinite(x)for l in me.uv_layers.active.data for x in l.uv)
# Actual connected-sweep edges manifold locally; welded branch union is not claimed.
co=collections.Counter(tuple(sorted((i,j))) for p in me.polygons for i,j in zip(p.vertices,list(p.vertices)[1:]+list(p.vertices)[:1]))
assert all(n==2 for n in co.values())
# Blender actual evaluated dependency-graph instances.
dg=bpy.context.evaluated_depsgraph_get();inst=collections.Counter()
for i in dg.object_instances:
 if i.is_instance:
  o=i.object
  if o:inst[o.original.name]+=1
proof={'actual_point_carriers_each':N,'two_exact_canonical_ID_streams':True,'all_woody_and_blade_point_coordinates_float32_exact':True,'all_petiole_endpoints_max_m':mx,'wood_vertices':len(me.vertices),'wood_triangles':len(me.loop_triangles),'wood_edge_nonmanifold_local':sum(n!=2 for n in co.values()),'wood_metric_uv_finite':True,'actual_depsgraph_instances_by_object':dict(inst)}
print(json.dumps(proof,indent=2))
(P/'reopen-proof.json').write_text(json.dumps(proof,indent=2))
