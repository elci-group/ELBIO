import bpy,json
from pathlib import Path
from mathutils import Vector as V
D=Path('/tmp/elbio-wave21-nettle');bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T014-V02.blend'));scene=bpy.context.scene
c=bpy.data.collections['REVIEW STUDIO | excluded from native stream']
def obj(name,data,pos,target):
 o=bpy.data.objects.new(name,data);c.objects.link(o);o.location=pos;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def light(pos,target,w,size):
 d=bpy.data.lights.new('Area','AREA');d.energy=w;d.size=size;obj('Area',d,pos,target)
def camera(pos,target,scale):
 d=bpy.data.cameras.new('Review camera');d.type='ORTHO';d.ortho_scale=scale;scene.camera=obj('Review camera',d,pos,target)
world=bpy.data.worlds.new('Reference-style neutral backdrop');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.20,.22,1);world.node_tree.nodes['Background'].inputs[1].default_value=.35;scene.world=world
light((1.4,-1.4,1.7),(0,0,.5),64,1.1);light((-1.2,1.4,1.4),(0,0,.5),48,1.0);light((.5,-1.1,1.1),(0,0,.5),32,.8)
camera((1.2,-1.7,1.45),(0,0,.34),1.12)
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
scene.render.resolution_x=750;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88
scene.render.filepath=str(D/'blender-whole.jpg');bpy.ops.render.render(write_still=True)
q=V(json.load(open(D/'organ-manifest.json'))['panicles'][5]['center']);camera(q+V((.14,-.16,.12)),q,.12)
scene.render.resolution_x=800;scene.render.resolution_y=680;scene.render.filepath=str(D/'blender-macro.jpg');bpy.ops.render.render(write_still=True)
