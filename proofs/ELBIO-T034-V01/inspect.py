import bpy, mathutils, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/tmp/elbio-wave11/mallard.glb')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in meshes: 
 o.data.calc_loop_triangles()
 print(o.name, len(o.data.vertices),len(o.data.loop_triangles), list(o.dimensions), list(o.location), 'mats',[(m.name if m else None) for m in o.data.materials])
pts=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]; lo=mathutils.Vector(tuple(min(p[i] for p in pts) for i in range(3))); hi=mathutils.Vector(tuple(max(p[i] for p in pts) for i in range(3))); center=(lo+hi)*.5; size=max(hi-lo);print('Bounds',lo,hi)
bpy.ops.object.camera_add(location=center+mathutils.Vector((2.1,-2.4,1.0))*size); camera=bpy.context.object;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=size*1.65
s=bpy.context.scene;s.camera=camera;s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='TEXTURE';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.filepath='/tmp/elbio-wave11/mallard.png';bpy.ops.render.render(write_still=True)
