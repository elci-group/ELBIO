import bpy,bmesh,math,json
from pathlib import Path
tris=0;meshes=0;bad=0;nonman=0;materials=set();uvcount=0;armatures=0;bones=0
for o in bpy.context.scene.objects:
 if o.type=='ARMATURE':armatures+=1;bones+=len(o.data.bones)
 if o.type!='MESH':continue
 m=o.data;meshes+=1;m.calc_loop_triangles();tris+=len(m.loop_triangles);bm=bmesh.new();bm.from_mesh(m)
 nonman+=sum(not e.is_manifold for e in bm.edges);bm.free()
 assert m.materials and m.uv_layers
 for l in m.uv_layers:
  uvcount+=len(l.data);assert all(math.isfinite(v) for x in l.data for v in x.uv)
 for f in m.loop_triangles:
  bad+=f.area<=0
  mt=m.materials[f.material_index];assert mt is not None;materials.add(mt.name)
assert meshes==32 and tris==35016 and bones==27 and nonman==0 and bad==0
print('PARENT REOPEN',meshes,tris,armatures,bones,nonman,bad,uvcount,len(materials))
print('COLLECTIONS',[(c.name,len(c.objects)) for c in bpy.data.collections])
