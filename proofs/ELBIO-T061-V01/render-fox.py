import bpy,os,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent;s=bpy.context.scene;cam=s.camera;hair=bpy.data.objects['T061 GROOM | source-rooted guard fibers'];s.frame_set(369);bpy.context.view_layer.update();s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.samples=14;s.cycles.use_denoising=False;s.cycles.use_denoising=False;s.render.resolution_x=1100;s.render.resolution_y=720
def pose(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();p=np.array([e.matrix_world@v.co for v in q.vertices],float);e.to_mesh_clear();return p
p=np.concatenate([pose(bpy.data.objects[n])for n in ('Object_48','Object_49')]);center=Vector((p.min(0)+p.max(0))*.5);diag=max(np.ptp(p,0));up=Vector((0,0,1));f=Vector((1,0,0));side=f.cross(up).normalized()
def view(delta):
 cam.location=center+delta*diag;fw=(center-cam.location).normalized();right=fw.cross(up).normalized();cu=right.cross(fw).normalized();cam.rotation_euler=Matrix((right,cu,-fw)).transposed().to_euler();cam.data.ortho_scale=diag*1.34
for k,d in [('three-quarter',side*1.4+f*1.05+up*.35),('profile',side*1.7+up*.14)]:
 view(d)
 for include in (False,True):
  hair.hide_render=not include;s.render.filepath=str(D/('v2-groom-'+('on'if include else'off')+'-'+k+'.jpg'));bpy.ops.render.render(write_still=True)
hair.hide_render=False
