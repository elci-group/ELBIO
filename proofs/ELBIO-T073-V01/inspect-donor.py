import bpy,sys,math
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p/'common-toad-source.glb'))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH');print('bounds', [tuple(v)for v in o.bound_box])
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.world=bpy.data.worlds.new('Neutral');s.world.color=(.22,.22,.22)
def light(name,pos,power,size):
 d=bpy.data.lights.new(name,'AREA');q=bpy.data.objects.new(name,d);s.collection.objects.link(q);q.location=pos;d.energy=power;d.shape='DISK';d.size=size;q.rotation_euler=(-q.location).to_track_quat('-Z','Y').to_euler()
light('Key',(-3,-4,4),500,4);light('Fill',(3,-1,2),250,3);light('Rim',(0,4,3),350,3)
c=bpy.data.cameras.new('Cam');cam=bpy.data.objects.new('Cam',c);s.collection.objects.link(cam);s.camera=cam;c.type='ORTHO';c.ortho_scale=2.5
for k,pos in enumerate([(2.8,-4,1.7),(2.8,4,1.7),(4,0,.6),(0,0,4)]):
 cam.location=pos;cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(p/f'donor-{k}.jpg');bpy.ops.render.render(write_still=True)
