import bpy,math
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T024-V01.blend'))
scene=bpy.context.scene
root=next(c for c in bpy.data.collections if c.get('asset_id')=='ELBIO-T024-V01')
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
world=bpy.data.worlds.new('Neutral backdrop');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.13,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45;scene.world=world
light((1.2,-1.1,1.7),(0,0,.34),72,1.0);light((-1.0,1.2,1.3),(0,0,.40),42,.8);light((1.1,.4,1.1),(0,0,.40),30,.7)
# Centre actual camera-space bbox including root from the re-opened master; fit both axes.
direction=V((.50,-.72,.48)).normalized();qrot=(-direction).to_track_quat('-Z','Y');right=qrot@V((1,0,0));up=qrot@V((0,1,0))
coords=[o.matrix_world@v.co for o in root.all_objects for v in o.data.vertices];rx=[v.dot(right) for v in coords];rz=[v.dot(up) for v in coords];d0=sum(v.dot(direction) for v in coords)/len(coords)
ctr=right*((min(rx)+max(rx))/2)+up*((min(rz)+max(rz))/2)+direction*d0;scale=max(max(rx)-min(rx),1.5*(max(rz)-min(rz)))*1.14
camera(ctr+direction*.32,ctr,scale)
scene.view_settings.view_transform='Standard';scene.render.engine='CYCLES';scene.cycles.samples=80;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
scene.render.resolution_x=900;scene.render.resolution_y=600;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=85
scene.render.filepath=str(D/'blender-whole.jpg');bpy.ops.render.render(write_still=True)
import json
q=V(json.loads((D/'organ-manifest.json').read_text())['heads'][0]['top_m']);camera(q+V((.035,-.045,.018)),q,.023)
scene.camera.data.clip_start=.0001
scene.render.resolution_x=760;scene.render.resolution_y=560;scene.render.filepath=str(D/'blender-macro.jpg');bpy.ops.render.render(write_still=True)
