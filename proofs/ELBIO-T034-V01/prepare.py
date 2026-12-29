import bpy, bmesh, json, mathutils, numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/'mallard.glb'))
# Preserve original donor untouched in file as hidden source collection.
scene=bpy.context.scene
src=bpy.data.collections.new('SOURCE • EvieMarie • CC BY 4.0');scene.collection.children.link(src)
for o in list(scene.objects):
 if o.type=='MESH':
  for c in list(o.users_collection):c.objects.unlink(o)
  src.objects.link(o)
  o.hide_render=True;o.hide_viewport=True
cand=bpy.data.collections.new('ELBIO-T034-V01 • adult male breeding form');scene.collection.children.link(cand)
orig=list(src.objects);pts=np.array([tuple(o.matrix_world@v.co) for o in orig for v in o.data.vertices]);lo=pts.min(0);hi=pts.max(0)
scale=.58/(hi[1]-lo[1]);mid=mathutils.Vector(((hi[0]+lo[0])/2,(hi[1]+lo[1])/2,lo[2]));rot=mathutils.Matrix(((0,-1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)));xf=mathutils.Matrix.Scale(scale,4)@rot@mathutils.Matrix.Translation(-mid)
copies=[]
for o in orig:
 n=o.copy();n.data=o.data.copy();cand.objects.link(n);n.hide_render=False;n.hide_viewport=False;n.matrix_world=xf@o.matrix_world;n.parent=None;n.matrix_world=xf@o.matrix_world;copies.append(n)
# Bake metric transform; preserve individual source materials and UVs.
bpy.ops.object.select_all(action='DESELECT')
for o in copies:o.select_set(True)
bpy.context.view_layer.objects.active=copies[1];bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.join();o=bpy.context.object;o.name='Mallard • exterior candidate';m=o.data
def edgeqa(m):
 d={}
 for p in m.polygons:
  for e in p.edge_keys:d[e]=d.get(e,0)+1
 return {'vertices':len(m.vertices),'faces':len(m.polygons),'open':sum(n==1 for n in d.values()),'nonmanifold':sum(n>2 for n in d.values())}
before=edgeqa(m)
bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=2e-7);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update();welded=edgeqa(m)
print('before',before,'welded',welded)
# Triangulated donor smoothing limited to one true subdivision level; preserve source as editable hidden copy.
mod=o.modifiers.new('Source seam-aware refinement (candidate)','SUBSURF');mod.levels=1;mod.render_levels=1;mod.uv_smooth='PRESERVE_BOUNDARIES';bpy.ops.object.modifier_apply(modifier=mod.name)
for p in m.polygons:p.use_smooth=True
m.calc_loop_triangles();after=edgeqa(m)
# Triangles and per-face metric UVs; triangulation only after modifier.
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY',ngon_method='BEAUTY');bpy.ops.object.mode_set(mode='OBJECT');m.calc_loop_triangles()
uv=m.uv_layers.active
metric=m.uv_layers.new(name='TexMatUV');role=m.attributes.new('texmat_page','INT','FACE')
for p in m.polygons:
 pos=[m.vertices[i].co for i in p.vertices];center=sum(pos,mathutils.Vector())/len(pos);normal=p.normal;axis=max(range(3),key=lambda i:abs(normal[i]));a,b=[i for i in range(3)if i!=axis]
 # approximate material roles by source object material and conservative anatomical zones; explicitly not segmentation.
 page=77 if m.materials[p.material_index].name=='Material.002' else 76 if center.z<.11 else 75
 role.data[p.index].value=page
 for k,v in zip(p.loop_indices,pos):metric.data[k].uv=(v[a]/.008,v[b]/.008)
m.uv_layers.active=uv
o['source']='EvieMarie (Yvonne DeBandi), Mallard Duck - Male, CC BY 4.0, 8e460c98b5364c55b5ac4260ece97114'
o['texmat_scope']='75 feather / 76 lower extremity / 77 source eye-material proxy; not measured biological anatomy. 58 cm projected bill-tail nominal.'
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
# Camera set for review only.
coords=[v.co for v in m.vertices];l=mathutils.Vector(tuple(min(p[i] for p in coords)for i in range(3)));h=mathutils.Vector(tuple(max(p[i]for p in coords)for i in range(3)));c=(l+h)*.5;size=max(h-l)
bpy.ops.object.camera_add(location=c+mathutils.Vector((1.3,-2.4,.7))*size);camera=bpy.context.object;camera.rotation_euler=(c-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=size*1.5;scene.camera=camera
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.color_type='TEXTURE';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.render.resolution_x=900;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.filepath=str(D/'candidate.png')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T034-V01-Mallard-HOLD.blend'));bpy.ops.render.render(write_still=True)
qa={'source_before_join':before,'welded':welded,'subdivided':after,'triangle_candidate':edgeqa(m),'nominal_source_scale':scale,'bounds_m':[list(l),list(h)],'materials':[x.name for x in m.materials],'roles':{str(i):sum(x.value==i for x in role.data)for i in (75,76,77)}}
(D/'candidate-qa.json').write_text(json.dumps(qa,indent=2));print(qa)
