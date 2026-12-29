import bpy, json, hashlib, pathlib
from mathutils import Vector
import numpy as np
D=pathlib.Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/'robin.glb'))
objs=[o for o in bpy.data.objects if o.type=='MESH'];q=[]
for o in objs:
 a=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);o.data.calc_loop_triangles();q.append(dict(name=o.name,verts=len(a),tris=len(o.data.loop_triangles),bounds=[a.min(0).tolist(),a.max(0).tolist()],mats=[m.name for m in o.data.materials],parent=o.parent.name));print(q[-1])
(D/'source-inspect.json').write_text(json.dumps(q,indent=2))
# Keep plane visible in source review if present; separate isolated bird geometry by name/hierarchy.
b=objs[0];b=max(objs,key=lambda o:len(o.data.vertices))
for o in objs:o.hide_render=o!=b
a=np.array([tuple(b.matrix_world@v.co)for v in b.data.vertices]);c=Vector((a.min(0)+a.max(0))*.5);d=max(np.ptp(a,axis=0));s=bpy.context.scene
w=bpy.data.worlds.new('Neutral audit studio');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.1,.12,.15,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
for loc,energy,size in [((1.5,1.0,1.8),140,1.1),((-1,-1.2,.8),95,1.2)]:
 l=bpy.data.lights.new('Area','AREA');l.energy=energy*d*d;l.shape='DISK';l.size=size*d;o=bpy.data.objects.new('Area',l);s.collection.objects.link(o);o.location=c+Vector(loc)*d;o.rotation_euler=(c-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Audit',bpy.data.cameras.new('Audit'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=max(10,d*20);cam.data.clip_start=d*.001;cam.data.ortho_scale=d*1.2;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.resolution_x=650;s.render.resolution_y=500;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG'
for i,los in enumerate([(2,0,.25),(0,-2,.25),(1.2,1.2,.5)]):
 cam.location=c+Vector(los)*d;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/f'source-{i}.jpg');bpy.ops.render.render(write_still=True)
