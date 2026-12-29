import bpy,bmesh,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).parent;S=bpy.context.scene;rig=bpy.data.objects['ELBIO-T086-V01 articulated rig'];obs=[o for o in S.objects if o.type=='MESH'];out={'meshes':len(obs),'bones':len(rig.data.bones),'mesh_triangles':0,'texmat_unbound':0,'nonmanifold_edges':0,'finite_uv_loops':0,'degenerate_metric_uv':0,'active_photo_uv_degenerate':0,'wing_shells':{},'pose_frames':{}}
S.frame_set(1);xs=[]
for o in obs:
 m=o.data;bm=bmesh.new();bm.from_mesh(m);out['nonmanifold_edges']+=sum(not e.is_manifold for e in bm.edges);bm.free();m.calc_loop_triangles();out['mesh_triangles']+=len(m.loop_triangles)
 for f in m.polygons:
  mat=m.materials[f.material_index];out['texmat_unbound']+=not(mat and 66<=mat['texmat_page']<=71)
 for name,key in [('PhotoUV','active_photo_uv_degenerate'),('MetricUV','degenerate_metric_uv')]:
  uv=m.uv_layers[name]
  for v in uv.data: assert all(math.isfinite(z)for z in v.uv);out['finite_uv_loops']+=1
  for t in m.loop_triangles:
   if name=='PhotoUV' and not any(n.type=='TEX_IMAGE' and n.image for n in m.materials[t.material_index].node_tree.nodes):continue
   a,b,c=[uv.data[j].uv for j in t.loops];d=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x));out[key]+=d<1e-16
 assert all(len(v.groups)==1 and abs(v.groups[0].weight-1)<1e-6 for v in m.vertices)
 if 'transparent cambered membrane' in o.name:
  n=len(m.vertices)//2;d=[(m.vertices[i].co-m.vertices[i+n].co).length*1000 for i in range(n)]
  out['wing_shells'][o.name]={'paired_vertices':n,'min_vertical_thickness_mm':min(d),'max_vertical_thickness_mm':max(d)};xs.extend(v.co.x*1000 for v in m.vertices)
out['wingspan_mm']=max(xs)-min(xs)
for fr in [1,8,16,24]:
 S.frame_set(fr);dep=bpy.context.evaluated_depsgraph_get();err=0;tips={}
 for o in obs:
  ev=o.evaluated_get(dep);m=ev.to_mesh();a=[ev.matrix_world@v.co for v in m.vertices];assert all(math.isfinite(x)for p in a for x in p)
  for e in m.edges:
   i,j=e.vertices;foo=(a[i]-a[j]).length;bar=(o.matrix_world@o.data.vertices[i].co-o.matrix_world@o.data.vertices[j].co).length;err=max(err,abs(foo-bar))
  if 'transparent cambered membrane'in o.name:tips[o.name]=[x*1000 for x in max(a,key=lambda p:abs(p.x))]
  ev.to_mesh_clear()
 out['pose_frames'][fr]={'max_edge_delta_mm':err*1000,'wing_tip_mm':tips};assert err<1e-7
assert out['nonmanifold_edges']==out['texmat_unbound']==0
(P/'reopen-qa.json').write_text(json.dumps(out,indent=2));print(out)
