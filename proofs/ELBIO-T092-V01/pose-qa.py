import bpy,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).parent;S=bpy.context.scene
r=bpy.data.objects['ELBIO-T092-V01 articulated rig'];obs=[o for o in S.objects if o.type=='MESH'];poses={}
for frame in [1,8,16,24,32]:
 S.frame_set(frame);deps=bpy.context.evaluated_depsgraph_get();rec={}
 for o in obs:
  e=o.evaluated_get(deps);m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];assert all(math.isfinite(v)for p in a for v in p)
  errors=[abs((a[k.vertices[0]]-a[k.vertices[1]]).length-k0.calc_length())if False else abs((a[k.vertices[0]]-a[k.vertices[1]]).length-(o.matrix_world@o.data.vertices[k.vertices[0]].co-o.matrix_world@o.data.vertices[k.vertices[1]].co).length)for k in m.edges]
  assert max(errors,default=0)<1e-7
  rec[o.name]={'max_edge_delta_mm':max(errors,default=0)*1e3}
  if 'membrane' in o.name:
   tip=max(a,key=lambda p:abs(p.x)); rec[o.name].update({'tip_mm':[x*1000 for x in tip],'bone_head_mm':[x*1000 for x in r.pose.bones[o['bone']].head],'z_min_mm':min(v.z for v in a)*1000,'z_max_mm':max(v.z for v in a)*1000})
  e.to_mesh_clear()
 poses[frame]=rec
out={'pose_frames':list(poses),'max_rigid_edge_length_delta_mm':max(v['max_edge_delta_mm']for f in poses.values()for v in f.values()),'all_weights_rigid_normalized': all(len(v.groups)==1 and abs(v.groups[0].weight-1)<1e-6 for o in obs for v in o.data.vertices),'poses':{k:{n:v for n,v in f.items()if 'membrane'in n}for k,f in poses.items()}}
assert out['all_weights_rigid_normalized'];(P/'pose-qa.json').write_text(json.dumps(out,indent=2));print(out['max_rigid_edge_length_delta_mm']);print(out['poses'][16])
