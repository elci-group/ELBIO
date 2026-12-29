import bpy,json,numpy as np,glob,bmesh,hashlib,struct
from pathlib import Path
S=bpy.data.collections['WINTER_SCAFFOLD_inferred_geometry'];C=bpy.data.collections['REFERENCE_registered_raw_points']
qa={'path_meshes':len(S.objects),'triangles':0,'vertices':0,'nonmanifold_edges':0,'degenerate_triangles':0,'metric_uv_degenerate_triangles':0,'unbound_faces':0,'reference_sources':{}}
for ob in S.objects:
 me=ob.data;bm=bmesh.new();bm.from_mesh(me);qa['nonmanifold_edges']+=sum(not e.is_manifold for e in bm.edges);bm.free();me.calc_loop_triangles();qa['triangles']+=len(me.loop_triangles);qa['vertices']+=len(me.vertices)
 uv=me.uv_layers['MetricUV'].data
 for tri in me.loop_triangles:
  qa['degenerate_triangles']+=int(tri.area<1e-12)
  a,b,c=[uv[i].uv for i in tri.loops];qa['metric_uv_degenerate_triangles']+=abs((b-a).cross(c-a))<1e-12
  qa['unbound_faces']+=int(not ob.data.materials or not ob.get('texmat_role'))
for ob in C.objects:
 n=np.load(ob.name+'.npy');coords=np.array([v.co[:] for v in ob.data.vertices]);qa['reference_sources'][ob.name]={'points':len(coords),'max_abs_diff_m':float(abs(coords-n).max()),'hidden':ob.hide_render}
assert qa['triangles']>0 and qa['nonmanifold_edges']==0 and qa['degenerate_triangles']==0 and qa['metric_uv_degenerate_triangles']==0 and qa['unbound_faces']==0
assert all(x['max_abs_diff_m']<.000002 and x['hidden'] for x in qa['reference_sources'].values())
json.dump(qa,open('audit.json','w'),indent=2);print(json.dumps(qa,indent=2))
