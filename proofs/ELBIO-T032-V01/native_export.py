"""Independent Blender reopen, rest pose, semantic-material and armature audit."""
import bpy,struct,math,json,collections,hashlib,os
from pathlib import Path
from mathutils import Vector
O=Path(os.environ['OUT']);R=Path(os.environ['RAM'])
bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
asset=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'))
rig=next(o for o in asset.objects if o.type=='ARMATURE')
deps=bpy.context.evaluated_depsgraph_get();roles=collections.Counter();n=bad=uvfix=zero=0
records=[];bound=[];faces=0
def det(uv):return abs((uv[1][0]-uv[0][0])*(uv[2][1]-uv[0][1])-(uv[2][0]-uv[0][0])*(uv[1][1]-uv[0][1]))
with open(R/'moorhen.wltri','wb') as f:
 f.write(struct.pack('<8sI',b'WLTRI01\0',0))
 for ob in asset.objects:
  if ob.type!='MESH':continue
  original=ob.data;att=original.attributes.get('texmat_page');assert att and att.domain=='FACE'
  assert all(att.data[p.index].value==original.materials[p.material_index]['texmat_page'] for p in original.polygons)
  vweights=[sum(g.weight for g in v.groups) for v in original.vertices];assert all(abs(w-1)<1e-4 for w in vweights)
  faces+=len(original.polygons)
  o=ob.evaluated_get(deps);m=o.to_mesh();m.calc_loop_triangles();uv=m.uv_layers.active
  for tr in m.loop_triangles:
   mat=m.materials[tr.material_index];page=mat['texmat_page'];rgb=mat['base_rgb'];vs=[o.matrix_world@m.vertices[ix].co for ix in tr.vertices]
   if not all(math.isfinite(x) for p in vs for x in p):bad+=1;continue
   norm=(vs[1]-vs[0]).cross(vs[2]-vs[0]);area=norm.length
   if area<=1e-13:zero+=1;continue
   uvs=[tuple(uv.data[i].uv) for i in tr.loops] if uv else []
   if len(uvs)!=3 or det(uvs)<1e-10:
    k=max(range(3),key=lambda s:abs(norm[s]));a,b=[(1,2),(0,2),(0,1)][k];uvs=[(v[a]*52,v[b]*52) for v in vs];uvfix+=1
   assert det(uvs)>1e-14 and 66<=page<78 and all(math.isfinite(x) for t in uvs for x in t)
   # Native preview centred at anatomical body mid-height, metre scale.
   # Map Blender X-forward, Y-side, Z-up to native X-side, Y-up, Z-forward.
   v=[(p.y,p.z-.146,p.x,*uvs[j]) for j,p in enumerate(vs)]
   f.write(struct.pack('<BBBB15f',page,*rgb,*(x for p in v for x in p)));n+=1;roles[page]+=1;bound.extend(vs)
  records.append(dict(name=ob.name,triangles=len(m.loop_triangles),vertices=len(original.vertices),faces=len(original.polygons),weighted=True))
  o.to_mesh_clear()
 f.seek(0);f.write(struct.pack('<8sI',b'WLTRI01\0',n))
assert bad==0 and len(roles)==12 and n==sum(roles.values())
# Actual skeleton pose: verify 1→24 head and tail motion finite; return to rest.
def points(ob):
 x=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=x.to_mesh();a=[tuple(x.matrix_world@v.co) for v in me.vertices];x.to_mesh_clear();return a
head=next(o for o in asset.objects if o.name.startswith('08L'));tail=next(o for o in asset.objects if o.name.startswith('05 |'))
a,b=points(head),points(tail);bpy.context.scene.frame_set(24);bpy.context.view_layer.update();aa,bb=points(head),points(tail)
delta=lambda x,y:max((Vector(u)-Vector(v)).length for u,v in zip(x,y))
hd,td=delta(a,aa),delta(b,bb);assert hd>1e-4 and td>1e-4
bpy.context.scene.frame_set(1);bpy.context.view_layer.update();restored=max(delta(a,points(head)),delta(b,points(tail)));assert restored<1e-7
d={'blend_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'native_triangle_sha256':hashlib.sha256((R/'moorhen.wltri').read_bytes()).hexdigest(),'n_triangles':n,'n_source_faces':faces,'roles':dict(roles),'nonfinite_removed':bad,'zero_area_removed':zero,'singular_uv_reprojected':uvfix,'all_source_face_bindings':True,'all_vertices_weight_normalized':True,'source_meshes':records,'pose_frame24_head_max_displacement_m':hd,'pose_frame24_tail_max_displacement_m':td,'restored_frame1_max_displacement_m':restored,'scope':'Detached held QA asset; synthetic optical pages only, no production bank.'}
(O/'native-geometry.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d))
