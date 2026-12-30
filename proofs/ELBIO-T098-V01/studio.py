import bpy,math
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T098-V01.blend'))
scene=bpy.context.scene
root=next(c for c in bpy.data.collections if c.get('asset_id')=='ELBIO-T098-V01')
review=bpy.data.collections.new('Studio review only');scene.collection.children.link(review)
nt=0
for o in root.all_objects:o.data.calc_loop_triangles();nt+=len(o.data.loop_triangles)
print("Review triangles",nt)
def obj(name,data,pos,target):
 o=bpy.data.objects.new(name,data);review.objects.link(o);o.location=pos;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def light(pos,target,w,size):
 d=bpy.data.lights.new('Area','AREA');d.energy=w;d.size=size;obj('Area',d,pos,target)
def camera(pos,target,scale):
 d=bpy.data.cameras.new('Review camera');d.type='ORTHO';d.clip_start=.0001;d.ortho_scale=scale;scene.camera=obj('Review camera',d,pos,target)
world=bpy.data.worlds.new('Neutral backdrop');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.23,.28,.30,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45;scene.world=world
light((.032,-.028,.052),(0,-.006,.002),.079,.029);light((-.019,.022,.037),(0,-.004,.003),.033,.023);light((.001,-.034,.026),(0,-.005,.003),.022,.018)
camera((.034,.033,.041),(0,-.004,.0026),.034)
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.65;scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
scene.render.resolution_x=900;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=85
scene.render.filepath=str(D/'blender-whole.jpg');bpy.ops.render.render(write_still=True)
q=V((0,.0018,.003));camera(q+V((.014,.016,.024)),q,.012)
scene.render.resolution_x=800;scene.render.resolution_y=660;scene.render.filepath=str(D/'blender-macro.jpg');bpy.ops.render.render(write_still=True)
