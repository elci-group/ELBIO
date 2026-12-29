import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent;bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-Wetland-T014-T015-4-Stages-V2.blend'));sc=bpy.context.scene;Q=json.load(open(D/'qa.json'))
camd=bpy.data.cameras.new('Isolated QA');cam=bpy.data.objects.new('Isolated QA',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48;sc.cycles.use_denoising=False;sc.render.resolution_x=720;sc.render.resolution_y=780;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
sc.world=bpy.data.worlds.new('Neutral lit QA studio');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.45,.48,.42,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.24
sc.view_settings.view_transform='AgX'
lights=[]
for n in ['key','fill','rim']:
 z=bpy.data.lights.new(n,'AREA');o=bpy.data.objects.new(n,z);sc.collection.objects.link(o);lights.append(o)
for C in list(sc.collection.children):
 if not C.name.startswith('ELBIO-T') or not Q[C.name]['id'].endswith('02'):continue
 for c in sc.collection.children:c.hide_render=c!=C;c.hide_viewport=c!=C
 q=Q[C.name];lo,hi=map(Vector,q['bounds']);center=(lo+hi)/2;span=max(hi-lo);cam.location=center+Vector((.7,-1,.35)).normalized()*span*3;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=span*1.27
 for i,(o,offset,power) in enumerate(zip(lights,[(1,-1,1.6),(-1,-.4,.7),(.3,1.3,1.1)],[70,35,45])):
  o.location=center+Vector(offset)*span;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power*span*span;o.data.shape='DISK';o.data.size=span*.8
 sc.render.filepath=str(D/(q['id']+'-pbr.jpg'));bpy.ops.render.render(write_still=True)
