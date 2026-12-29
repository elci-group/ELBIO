import bpy, numpy as np, pathlib, hashlib,json
D=pathlib.Path(__file__).resolve().parent
def read(o):
 m=o.data;m.calc_loop_triangles();uv=m.uv_layers['UVMap']
 def hash_data(a):return hashlib.sha256(np.asarray(a).tobytes()).hexdigest()
 return dict(vertex=hash_data([v.co[:]for v in m.vertices]),face=hash_data([f.vertices[:] for f in m.loop_triangles]),loop=hash_data([f.loops[:] for f in m.loop_triangles]),source_uv=hash_data([u.uv[:]for u in uv.data]),normal=hash_data([n.vector[:]for n in m.corner_normals]),images={i.name:hashlib.sha256(i.packed_file.data).hexdigest()for i in bpy.data.images if i.packed_file})
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/'robin.glb'));src=read(bpy.data.objects['Object_4']);bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T047-V01-Robin.blend'));o=bpy.data.objects['Object_4'];final=read(o);assert src==final
m=o.data;roles=m.attributes['texmat_page'];assert len(roles.data)==len(m.polygons);assert {d.value for d in roles.data}=={77,80};assert bpy.data.objects['Object_6'].hide_render and bpy.data.objects['Object_6'].hide_viewport
v=np.array([tuple(o.matrix_world@v.co)for v in m.vertices]);assert abs(np.ptp(v[:,0])-.14)<1e-6
q={'exact_source_local_geometry_normals_uv_and_packed_images':True,'source_checksums':src,'metric_bounds':[v.min(0).tolist(),v.max(0).tolist()],'source_stage_hidden_presentation_plane':True,'texmat_face_count':len(roles.data),'skin_bones':0,'native_game_integrated':False}
(D/'independent-audit.json').write_text(json.dumps(q,indent=2));print(json.dumps(q))
