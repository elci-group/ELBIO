import bpy,math,json
from pathlib import Path
P=Path(__file__).parent;scene=bpy.context.scene;out={'wing_shells':{},'mesh_triangles':0,'finite_uv_loops':0,'degenerate_photoUV_triangles':0,'degenerate_metricUV_triangles':0,'photoUV_degenerate_active_image_material_triangles':0,'unbound_faces':0,'nonmanifold_edges':0}
import bmesh
w=[]
for o in scene.objects:
 if o.type!='MESH':continue
 m=o.data;m.calc_loop_triangles();out['mesh_triangles']+=len(m.loop_triangles)
 bm=bmesh.new();bm.from_mesh(m);out['nonmanifold_edges']+=sum(not e.is_manifold for e in bm.edges);bm.free()
 for name,key in [('PhotoUV','degenerate_photoUV_triangles'),('MetricUV','degenerate_metricUV_triangles')]:
  uv=m.uv_layers[name]
  for x in uv.data:
   assert all(math.isfinite(v)for v in x.uv);out['finite_uv_loops']+=1
  for t in m.loop_triangles:
   u,v,z=[uv.data[j].uv for j in t.loops];d=abs((v.x-u.x)*(z.y-u.y)-(v.y-u.y)*(z.x-u.x));out[key]+=d<1e-16
   if name=='PhotoUV' and d<1e-16 and any(n.type=='TEX_IMAGE' and n.image for n in m.materials[t.material_index].node_tree.nodes):out['photoUV_degenerate_active_image_material_triangles']+=1
 for f in m.polygons:
  mat=m.materials[f.material_index];out['unbound_faces']+=not bool(mat and 66<=mat['texmat_page']<=69)
 if 'membrane' in o.name:
  n=len(m.vertices)//2;delta=[(m.vertices[i].co-m.vertices[i+n].co).length*1000 for i in range(n)]
  w.extend([v.co.x*1000 for v in m.vertices]);out['wing_shells'][o.name]={'paired_vertices':n,'thickness_mm_min':min(delta),'thickness_mm_max':max(delta),'mesh_vertices':len(m.vertices),'attachment_bone':o['bone']}
out['wingspan_mesh_mm']=max(w)-min(w)
assert out['nonmanifold_edges']==out['unbound_faces']==0
(P/'geometry-qa.json').write_text(json.dumps(out,indent=2));print(out)
