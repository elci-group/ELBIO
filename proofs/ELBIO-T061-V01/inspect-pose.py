import bpy,numpy as np,math,json
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent;bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/'animated-donor.glb'));s=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');meshes=[o for o in bpy.data.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)];
for o in bpy.data.objects:
 if o.type=='MESH' and o not in meshes:o.hide_render=True
w=bpy.data.worlds.new('source inspection');w.use_nodes=True;s.world=w;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.13,.16,.19,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.37
cam=bpy.data.objects.new('source viewer',bpy.data.cameras.new('source viewer'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.resolution_x=800;s.render.resolution_y=530;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.50
lights=[]
for name,c,pow in [('Key',(1,.94,.85),35),('Fill',(.82,.91,1),18),('Rim',(1,.90,.76),24)]:d=bpy.data.lights.new(name,'AREA');d.color=c;d.shape='DISK';o=bpy.data.objects.new(name,d);s.collection.objects.link(o);lights.append((o,pow))
def worldpose(rest,fr):
 s.frame_set(fr);rig.data.pose_position='REST'if rest else'POSE';bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();pts=[]
 for o in meshes:
  e=o.evaluated_get(dg);me=e.to_mesh();pts.extend([tuple(e.matrix_world@v.co)for v in me.vertices]);e.to_mesh_clear()
 p=np.array(pts);cen=(p.min(0)+p.max(0))/2;ext=p.max(0)-p.min(0);diag=float(max(ext));up=Vector((0,1,0)if rest else(0,0,1));bone=rig.data.bones if rest else rig.pose.bones
 head=next(b for b in bone if 'Head_016'in b.name);pelvis=next(b for b in bone if 'Pelvis_02'in b.name);H=rig.matrix_world@(head.head_local if rest else head.head);P=rig.matrix_world@(pelvis.head_local if rest else pelvis.head);f=H-P;f-=up*f.dot(up);f.normalize();side=f.cross(up).normalized();return cen,ext,diag,up,f,side
out=[]
for rest,fr,label in [(True,0,'bind-standing'),(False,328,'pose-328'),(False,369,'pose-369'),(False,410,'pose-410')]:
 cen,e,diag,up,f,side=worldpose(rest,fr);center=Vector(cen);out.append({'label':label,'extent':e.tolist(),'center':cen.tolist(),'up':list(up),'forward':list(f),'side':list(side),'diag':diag});cam.data.clip_end=diag*10;cam.data.clip_start=diag*.0001;cam.data.ortho_scale=diag*1.3
 for (o,pow),delta in zip(lights,[side*.9+up+f*.6,-side*.9+up*.65,-f*.8+up*.75]):o.data.energy=pow*diag*diag;o.data.size=diag*1.1;o.location=center+delta*diag;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 for k,delta in [('profile',side*1.7+up*.14),('front',side*1.4+f*1.05+up*.35)][:2 if rest or fr==369 else 1]:
  cam.location=center+delta*diag;fw=(center-cam.location).normalized();right=fw.cross(up).normalized();cu=right.cross(fw).normalized();cam.rotation_euler=Matrix((right,cu,-fw)).transposed().to_euler();s.render.filepath=str(D/(label+'-'+k+'.jpg'));bpy.ops.render.render(write_still=True)
(D/'pose-inspection.json').write_text(json.dumps(out,indent=2))
