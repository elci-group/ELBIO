import bpy,math
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T012-V01.blend'))
scene=bpy.context.scene
root=next(c for c in bpy.data.collections if c.get('asset_id')=='ELBIO-T012-V01')
review=bpy.data.collections.new('Studio review only');scene.collection.children.link(review)
nt=0
for o in root.all_objects:o.data.calc_loop_triangles();nt+=len(o.data.loop_triangles)
print("Review triangles",nt)
def obj(name,data,pos,target):
 o=bpy.data.objects.new(name,data);review.objects.link(o);o.location=pos;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def light(pos,target,w,size):
 d=bpy.data.lights.new('Area','AREA');d.energy=w;d.size=size;obj('Area',d,pos,target)
def camera(pos,target,scale):
 d=bpy.data.cameras.new('Review camera');d.type='ORTHO';d.ortho_scale=scale;scene.camera=obj('Review camera',d,pos,target)
world=bpy.data.worlds.new('Neutral backdrop');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.23,.28,.30,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45;scene.world=world
light((1.2,-1.1,1.7),(0,0,.34),55,1.0);light((-1.0,1.2,1.3),(0,0,.40),32,.8);light((1.1,.4,1.1),(0,0,.40),28,.7)
camera((1.6,-2.8,1.25),(0,0,.42),1.95)
scene.view_settings.view_transform='Standard';scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
scene.render.resolution_x=900;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=85

import json
ms=json.load(open(D/'organ-manifest.json'))
r=next(r for r in ms['leaves'] if r['group']=='0-5-2' and r['terminal']) if any(r['group']=='0-5-2' and r['terminal'] for r in ms['leaves']) else next(r for r in ms['leaves'] if r['terminal'])
d=V(r['direction']); q=V(r['origin'])+d*r['length_m']*.5; side=d.cross(V((0,0,1))).normalized();normal=side.cross(d).normalized()
camera(q+normal*.18-d*.025,q,.125)
scene.render.resolution_x=760;scene.render.resolution_y=660;scene.render.filepath=str(D/'blender-leaf.jpg');bpy.ops.render.render(write_still=True)
